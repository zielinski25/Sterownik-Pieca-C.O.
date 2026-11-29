#!/usr/bin/env python3
"""Buduje zatwierdzoną obudowę R2.7 bez czterech kołnierzy i z 3 warstwami nad ESP.

Źródło musi być dokładnie:
    Amberis_R2_7_obudowa_wydluzone_scianki_okna_1.5mm.stl

Operacje geometryczne, w tej kolejności:
1. Usunięcie WYŁĄCZNIE dwóch odłączonych brył kołnierzy wokół dawnych
   otworów. Ich końce tworzyły cztery elementy zaznaczone przez użytkownika:
   * komponent 16 trójkątów, bbox 2,402 × 1,391 × 75,800 mm,
   * komponent 16 trójkątów, bbox 2,776 × 1,878 × 75,800 mm.
   Nie są to ściany głównej obudowy ani otwór LCD.
2. Dodanie nad końcem ESP trzech ostatnich warstw druku: 3 × 0,600 mm.
   Ostatnia pozioma powierzchnia Z=104,780 mm jest podnoszona do Z=106,580 mm
   i łączona pionowym pasem. Nic poniżej Z=104,780 mm nie jest przesuwane.

Nie jest to rozciąganie całej obudowy. Przód, okno LCD, główna ramka i cała
wcześniejsza geometria głównej bryły pozostają bez zmiany pozycji.

Użycie:
    python3 narzedzia/buduj_amberis_r2_7_bez_kolnierzy_3_warstwy_esp.py wejscie.stl wyjscie.stl

Obsługuje binarne STL i nie wymaga bibliotek zewnętrznych.
"""

from __future__ import annotations

import math
import struct
import sys
from collections import Counter, defaultdict, deque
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
        raise ValueError(f"Wejście nie jest poprawnym binarnym STL: {len(data)} B, oczekiwano {expected_size} B")

    vertices: list[Vertex] = []
    vertex_ids: dict[Vertex, int] = {}
    faces: list[Face] = []
    attributes: list[bytes] = []
    for triangle_index in range(triangle_count):
        offset = 84 + triangle_index * 50
        coordinates = struct.unpack_from("<9f", data, offset + 12)
        indices = []
        for coordinate_index in range(0, 9, 3):
            vertex = (
                coordinates[coordinate_index],
                coordinates[coordinate_index + 1],
                coordinates[coordinate_index + 2],
            )
            vertex_id = vertex_ids.get(vertex)
            if vertex_id is None:
                vertex_id = len(vertices)
                vertex_ids[vertex] = vertex_id
                vertices.append(vertex)
            indices.append(vertex_id)
        faces.append(tuple(indices))
        attributes.append(data[offset + 48 : offset + 50])
    return vertices, faces, attributes


def connected_face_components(faces: list[Face]) -> list[list[int]]:
    """Zwraca komponenty po wspólnych wierzchołkach, bez heurystyki nazw plików."""
    faces_at_vertex: dict[int, list[int]] = defaultdict(list)
    for face_index, face in enumerate(faces):
        for vertex_index in face:
            faces_at_vertex[vertex_index].append(face_index)

    unseen = set(range(len(faces)))
    components: list[list[int]] = []
    while unseen:
        start = unseen.pop()
        component = [start]
        queue = deque([start])
        while queue:
            face_index = queue.popleft()
            for vertex_index in faces[face_index]:
                for neighbor in faces_at_vertex[vertex_index]:
                    if neighbor in unseen:
                        unseen.remove(neighbor)
                        queue.append(neighbor)
                        component.append(neighbor)
        components.append(component)
    return components


def component_bounds(vertices: list[Vertex], faces: list[Face], component: list[int]) -> tuple[Vertex, Vertex]:
    used = {vertex_index for face_index in component for vertex_index in faces[face_index]}
    points = [vertices[vertex_index] for vertex_index in used]
    return (
        tuple(min(point[axis] for point in points) for axis in range(3)),
        tuple(max(point[axis] for point in points) for axis in range(3)),
    )


def is_obsolete_collar(vertices: list[Vertex], faces: list[Face], component: list[int]) -> bool:
    """Rozpoznaje tylko dwie małe, pionowe bryły kołnierzy po ich geometrii."""
    if len(component) != 16:
        return False
    lower, upper = component_bounds(vertices, faces, component)
    span = tuple(upper[axis] - lower[axis] for axis in range(3))
    return (
        1.0 < span[0] < 3.1
        and 1.0 < span[1] < 3.1
        and 75.0 < span[2] < 76.5
        and 13.0 < lower[2] < 13.3
        and 88.8 < upper[2] < 89.1
    )


def build(source: Path, destination: Path) -> tuple[int, int, int, int, float, float]:
    vertices, raw_faces, raw_attributes = parse_binary_stl(source)

    faces: list[Face] = []
    attributes: list[bytes] = []
    zero_faces = 0
    for face, attribute in zip(raw_faces, raw_attributes):
        _normal, area = triangle_normal_and_area(vertices, face)
        if area == 0.0:
            zero_faces += 1
            continue
        faces.append(face)
        attributes.append(attribute)

    collar_components = [
        component
        for component in connected_face_components(faces)
        if is_obsolete_collar(vertices, faces, component)
    ]
    if len(collar_components) != 2:
        raise ValueError(
            f"Oczekiwano dokładnie 2 odłączonych kołnierzy po 16 trójkątów; znaleziono {len(collar_components)}"
        )
    collar_faces = {face_index for component in collar_components for face_index in component}
    retained_faces = [face for face_index, face in enumerate(faces) if face_index not in collar_faces]
    retained_attributes = [attribute for face_index, attribute in enumerate(attributes) if face_index not in collar_faces]

    top_z = max(vertex[2] for vertex in vertices)
    top_faces: set[int] = set()
    for face_index, face in enumerate(retained_faces):
        normal, _area = triangle_normal_and_area(vertices, face)
        assert normal is not None
        on_top = all(abs(vertices[index][2] - top_z) <= TOP_PLANE_TOLERANCE_MM for index in face)
        if on_top and normal[2] > 0.9999:
            top_faces.add(face_index)
    if not top_faces:
        raise ValueError("Nie znaleziono końcowej poziomej powierzchni do podniesienia")

    edge_counts: Counter[tuple[int, int]] = Counter()
    oriented_edges: dict[tuple[int, int], tuple[int, int]] = {}
    for face_index in top_faces:
        a, b, c = retained_faces[face_index]
        for edge in ((a, b), (b, c), (c, a)):
            key = tuple(sorted(edge))
            edge_counts[key] += 1
            oriented_edges.setdefault(key, edge)
    boundary_edges = [oriented_edges[key] for key, count in edge_counts.items() if count == 1]
    if not boundary_edges:
        raise ValueError("Końcowa powierzchnia nie ma granicy do połączenia")

    top_vertices = sorted({vertex_index for face_index in top_faces for vertex_index in retained_faces[face_index]})
    raised_index: dict[int, int] = {}
    for vertex_index in top_vertices:
        x, y, z = vertices[vertex_index]
        raised_index[vertex_index] = len(vertices)
        vertices.append((x, y, z + ADDITION_MM))

    output_faces: list[Face] = []
    output_attributes: list[bytes] = []
    for face_index, (face, attribute) in enumerate(zip(retained_faces, retained_attributes)):
        if face_index in top_faces:
            output_faces.append(tuple(raised_index[index] for index in face))
        else:
            output_faces.append(face)
        output_attributes.append(attribute)

    for a, b in boundary_edges:
        a_raised, b_raised = raised_index[a], raised_index[b]
        output_faces.extend(((a, b, b_raised), (a, b_raised, a_raised)))
        output_attributes.extend((b"\x00\x00", b"\x00\x00"))

    header = b"Amberis R2.7; collars removed; ESP final +3 print layers"
    output = bytearray(header.ljust(80, b" ")[:80])
    output.extend(struct.pack("<I", len(output_faces)))
    for face, attribute in zip(output_faces, output_attributes):
        normal, area = triangle_normal_and_area(vertices, face)
        if normal is None or area == 0.0:
            raise ValueError("Transformacja utworzyła trójkąt zerowej powierzchni")
        output.extend(
            struct.pack(
                "<12f",
                *normal,
                *vertices[face[0]],
                *vertices[face[1]],
                *vertices[face[2]],
            )
        )
        output.extend(attribute)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(output)
    return len(output_faces), zero_faces, len(collar_faces), len(boundary_edges), top_z, top_z + ADDITION_MM


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(f"Użycie: {Path(sys.argv[0]).name} wejscie.stl wyjscie.stl")
    source, destination = map(Path, sys.argv[1:])
    triangles, zero, collar_triangles, edges, z_before, z_after = build(source, destination)
    print(
        f"Zapisano {destination}: {triangles} trójkątów; usunięto {collar_triangles} trójkąty 2 kołnierzy; "
        f"pominięto {zero} zerowych trójkątów; dodano 3 warstwy na obrysie {edges} krawędzi: "
        f"Z={z_before:.3f}->{z_after:.3f} mm"
    )


if __name__ == "__main__":
    main()
