#!/usr/bin/env python3
"""Dodaje trzy ostatnie warstwy nad końcem ESP w obudowie Amberis R2.7.

Wymaganie ustalone ze zrzutu ze slicera:
- obecnie nad końcem ESP jest tylko końcowa warstwa obudowy o 0,6 mm,
- należy DODAĆ nad nią trzy kolejne warstwy po 0,6 mm,
- pozostała geometria obudowy nie może zostać rozciągnięta ani przesunięta.

Skrypt bierze tylko najwyższą, poziomą powierzchnię modelu (Z = 104,780 mm),
przenosi ją o 1,800 mm w górę i wstawia między poziomy pionowe ścianki. To
jest rzeczywiste dodanie trzech końcowych warstw do drukowanego STL, a nie
rozciąganie ostatnich 2 mm całej obudowy.

Wynik:
- pierwotna końcowa warstwa 0,600 mm zostaje,
- dochodzą 3 x 0,600 mm = 1,800 mm,
- całkowita wysokość końcowej ścianki nad ESP: ok. 2,400 mm,
- maksimum Z: 104,780 -> 106,580 mm,
- wszystkie wierzchołki źródła poniżej Z = 104,780 mm pozostają identyczne.

Użycie:
    python3 narzedzia/dodaj_3_ostatnie_warstwy_za_esp_r2_7.py wejscie.stl wyjscie.stl

Działa na binarnych STL i nie wymaga bibliotek zewnętrznych.
"""

from __future__ import annotations

import math
import struct
import sys
from collections import Counter
from pathlib import Path

LAYER_HEIGHT_MM = 0.600
ADDITIONAL_LAYERS = 3
ADDITION_MM = LAYER_HEIGHT_MM * ADDITIONAL_LAYERS
TOP_PLANE_TOLERANCE_MM = 0.0001

Vertex = tuple[float, float, float]
Face = tuple[int, int, int]


def triangle_normal_and_area(vertices: list[Vertex], face: Face) -> tuple[Vertex | None, float]:
    a, b, c = (vertices[index] for index in face)
    ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    ac = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    cross = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(component * component for component in cross))
    if length < 2e-9:
        return None, 0.0
    return tuple(component / length for component in cross), length / 2.0


def parse_binary_stl(path: Path) -> tuple[list[Vertex], list[Face], list[bytes]]:
    data = path.read_bytes()
    if len(data) < 84:
        raise ValueError("Plik jest za krótki, aby był binarnym STL")
    triangle_count = struct.unpack_from("<I", data, 80)[0]
    expected_size = 84 + triangle_count * 50
    if len(data) != expected_size:
        raise ValueError(
            f"Wejście nie jest poprawnym binarnym STL: {len(data)} B, "
            f"oczekiwano {expected_size} B"
        )

    vertices: list[Vertex] = []
    indices: dict[Vertex, int] = {}
    faces: list[Face] = []
    attributes: list[bytes] = []
    for triangle_index in range(triangle_count):
        offset = 84 + triangle_index * 50
        coordinates = struct.unpack_from("<9f", data, offset + 12)
        face_indices = []
        for coordinate_index in range(0, 9, 3):
            vertex = (
                coordinates[coordinate_index],
                coordinates[coordinate_index + 1],
                coordinates[coordinate_index + 2],
            )
            index = indices.get(vertex)
            if index is None:
                index = len(vertices)
                indices[vertex] = index
                vertices.append(vertex)
            face_indices.append(index)
        faces.append(tuple(face_indices))
        attributes.append(data[offset + 48 : offset + 50])
    return vertices, faces, attributes


def build(source: Path, destination: Path) -> tuple[int, int, int, float, float]:
    vertices, raw_faces, raw_attributes = parse_binary_stl(source)

    # Usuwamy tylko 48 zerowych trójkątów obecnych w pliku wejściowym.
    faces: list[Face] = []
    attributes: list[bytes] = []
    skipped = 0
    for face, attribute in zip(raw_faces, raw_attributes):
        _normal, area = triangle_normal_and_area(vertices, face)
        if area == 0.0:
            skipped += 1
            continue
        faces.append(face)
        attributes.append(attribute)

    top_z = max(vertex[2] for vertex in vertices)
    top_faces: set[int] = set()
    for face_index, face in enumerate(faces):
        normal, _area = triangle_normal_and_area(vertices, face)
        assert normal is not None
        on_top = all(abs(vertices[index][2] - top_z) <= TOP_PLANE_TOLERANCE_MM for index in face)
        if on_top and normal[2] > 0.9999:
            top_faces.add(face_index)

    if not top_faces:
        raise ValueError("Nie znaleziono końcowej poziomej powierzchni do podniesienia")

    # Krawędzie występujące tylko raz są zewnętrzną granicą ostatniej warstwy.
    # Zachowujemy ich kierunek z poprawnie zorientowanych trójkątów top-face.
    edge_counts: Counter[tuple[int, int]] = Counter()
    oriented_edges: dict[tuple[int, int], tuple[int, int]] = {}
    for face_index in top_faces:
        a, b, c = faces[face_index]
        for edge in ((a, b), (b, c), (c, a)):
            key = tuple(sorted(edge))
            edge_counts[key] += 1
            oriented_edges.setdefault(key, edge)
    boundary_edges = [oriented_edges[key] for key, count in edge_counts.items() if count == 1]
    if not boundary_edges:
        raise ValueError("Końcowa powierzchnia nie ma granicy do połączenia")

    top_vertices = sorted({vertex_index for face_index in top_faces for vertex_index in faces[face_index]})
    raised_index: dict[int, int] = {}
    for vertex_index in top_vertices:
        x, y, z = vertices[vertex_index]
        raised_index[vertex_index] = len(vertices)
        vertices.append((x, y, z + ADDITION_MM))

    output_faces: list[Face] = []
    output_attributes: list[bytes] = []
    for face_index, (face, attribute) in enumerate(zip(faces, attributes)):
        if face_index in top_faces:
            output_faces.append(tuple(raised_index[index] for index in face))
            output_attributes.append(attribute)
        else:
            output_faces.append(face)
            output_attributes.append(attribute)

    # Dwie trójkątne ściany dla każdej granicznej krawędzi tworzą pionowy pas
    # trzech nowych warstw. Orientacja wynika z kierunku obrysu top-face.
    for a, b in boundary_edges:
        a_raised, b_raised = raised_index[a], raised_index[b]
        output_faces.extend(((a, b, b_raised), (a, b_raised, a_raised)))
        output_attributes.extend((b"\x00\x00", b"\x00\x00"))

    header = b"Amberis R2.7; final ESP wall +3 print layers (3x0.600mm)"
    output = bytearray(header.ljust(80, b" ")[:80])
    output.extend(struct.pack("<I", len(output_faces)))
    for face, attribute in zip(output_faces, output_attributes):
        normal, area = triangle_normal_and_area(vertices, face)
        if normal is None or area == 0.0:
            raise ValueError("Transformacja utworzyła trójkąt zerowej powierzchni")
        output.extend(struct.pack("<12f", *normal, *(vertices[face[0]]), *(vertices[face[1]]), *(vertices[face[2]])))
        output.extend(attribute)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(output)
    return len(output_faces), skipped, len(boundary_edges), top_z, top_z + ADDITION_MM


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(f"Użycie: {Path(sys.argv[0]).name} wejscie.stl wyjscie.stl")
    source, destination = map(Path, sys.argv[1:])
    triangles, skipped, edges, before_z, after_z = build(source, destination)
    print(
        f"Zapisano {destination}: {triangles} trójkątów; pominięto {skipped} zerowych trójkątów; "
        f"podniesiono obrys {edges} krawędzi: Z={before_z:.3f} -> {after_z:.3f} mm"
    )


if __name__ == "__main__":
    main()
