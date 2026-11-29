#!/usr/bin/env python3
"""Usuwa stopniowany kołnierz USB z obudowy Amberis R2.7.

Źródło musi być dokładnie:
    Amberis_R2_7_obudowa_wydluzone_scianki_okna_1.5mm.stl

Kolejność:
1. Wykonuje wcześniejsze, zatwierdzone operacje: usuwa 2 odłączone elementy
   starej ramki oraz dodaje 3 końcowe warstwy nad ESP.
2. W miejscu zaznaczonego na slicerze, stopniowanego kołnierza USB przywraca
   płaską ściankę.
3. Wycina w niej JEDEN prosty otwór Ø12,20 mm. Nie zostaje pierścień,
   pogłębienie ani dawny drugi otwór.

Parametry wynikają z pomiaru geometrii, nie z nazwy pliku:
* środek docelowego otworu: lokalnie U=-11,400 mm, Z=57,100 mm,
* dotychczasowy kołnierz obejmuje także stare centrum Z=52,100 mm,
* maksymalny promień kołnierza: ok. 8,3 mm,
* finalny prosty otwór: promień 6,10 mm.

Zostaje zwykły, już prosty otwór buzzera Ø12,8 mm. Okno LCD, poprawiona ramka
oraz pozycje całej pozostałej obudowy nie są przesuwane.

Wymaga: numpy, trimesh i manifold3d. Uruchomienie w środowisku CAD:
    /tmp/cadenv/bin/python narzedzia/buduj_amberis_r2_7_otwor_prosty_bez_kolnierza.py wejscie.stl wyjscie.stl
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import manifold3d as m3
import numpy as np
import trimesh

from buduj_amberis_r2_7_bez_kolnierzy_3_warstwy_esp import build as build_frame_and_esp_layers

# Układ lokalny skośnej ścianki z kołnierzem: mierzalny z geometrii STL.
NORMAL = np.array([0.8756, 0.4831, 0.0], dtype=float)
NORMAL /= np.linalg.norm(NORMAL)
ALONG_WALL = np.cross(NORMAL, [0.0, 0.0, 1.0])
ALONG_WALL /= np.linalg.norm(ALONG_WALL)
UP = np.array([0.0, 0.0, 1.0])
WALL_REFERENCE = 90.088

# Kołnierz był wspólną, stopniowaną pozostałością wokół starego i nowego
# środka. Dwa dyski o promieniu 9,20 mm obejmują go z naddatkiem, ale nie
# dotykają innych elementów obudowy.
OLD_CENTER_Z = 52.100
FINAL_CENTER_Z = 57.100
CENTER_U = -11.400
FILL_RADIUS_MM = 9.20
STRAIGHT_HOLE_RADIUS_MM = 6.10
OUTER_OVERLAP_MM = 0.030
WALL_FILL_DEPTH_MM = 6.250
HOLE_CUT_DEPTH_MM = 15.000
CYLINDER_SEGMENTS = 180


def to_manifold(mesh: trimesh.Trimesh) -> m3.Manifold:
    """Konwertuje zamkniętą siatkę trimesh do bryły CSG."""
    manifold = m3.Manifold(
        m3.Mesh(
            vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
            tri_verts=np.asarray(mesh.faces, dtype=np.uint32),
        )
    )
    if manifold.status() != m3.Error.NoError:
        raise ValueError(f"Siatka nie jest poprawną bryłą CSG: {manifold.status()}")
    return manifold


def from_manifold(manifold: m3.Manifold) -> trimesh.Trimesh:
    """Konwertuje wynik CSG na oczyszczony STL."""
    if manifold.status() != m3.Error.NoError:
        raise ValueError(f"Operacja CSG nie powiodła się: {manifold.status()}")
    raw = manifold.to_mesh()
    mesh = trimesh.Trimesh(
        vertices=np.asarray(raw.vert_properties)[:, :3],
        faces=np.asarray(raw.tri_verts),
        process=False,
    )
    mesh.merge_vertices()
    mesh.update_faces(mesh.nondegenerate_faces(height=1e-9))
    mesh.remove_unreferenced_vertices()
    if not mesh.is_watertight or not mesh.is_winding_consistent:
        raise ValueError("Wynik CSG nie jest poprawną zamkniętą siatką")
    return mesh


def cylinder_along_wall(radius: float, center_u: float, center_z: float, outside_d: float, depth: float) -> trimesh.Trimesh:
    """Cylinder z osią prostopadłą do skośnej ścianki, od zewnątrz do wnętrza."""
    cylinder = trimesh.creation.cylinder(radius=radius, height=depth, sections=CYLINDER_SEGMENTS)
    transform = np.eye(4)
    # Lokalne osie cylindra: X=poziom w ściance, Y=pion, Z=w głąb (-NORMAL).
    transform[:3, :3] = np.column_stack([ALONG_WALL, UP, -NORMAL])
    cylinder.apply_transform(transform)
    cylinder.apply_translation(
        NORMAL * (outside_d - depth / 2.0) + ALONG_WALL * center_u + UP * center_z
    )
    return cylinder


def seal_micro_boundary_loops(mesh: trimesh.Trimesh) -> int:
    """Zamyka dwa trójkątne mikroubytki (<0,002 mm) obecne w pliku źródłowym.

    Nie zmieniają widocznej geometrii; są tylko konieczne, aby CSG nie odrzucił
    prawidłowej wizualnie siatki. Pętle są rozpoznawane po krawędziach brzegowych
    i ich rozmiarze, a nie po indeksach wierzchołków.
    """
    edge_count: dict[tuple[int, int], int] = {}
    edge_direction: dict[tuple[int, int], tuple[int, int]] = {}
    for face in mesh.faces:
        for a, b in ((int(face[0]), int(face[1])), (int(face[1]), int(face[2])), (int(face[2]), int(face[0]))):
            key = tuple(sorted((a, b)))
            edge_count[key] = edge_count.get(key, 0) + 1
            edge_direction.setdefault(key, (a, b))

    directed = [edge_direction[key] for key, count in edge_count.items() if count == 1]
    if not directed:
        return 0
    starts = {a: b for a, b in directed}
    if len(starts) != len(directed):
        raise ValueError("Nieoczekiwana, rozgałęziona pętla brzegowa")

    loops: list[list[int]] = []
    not_visited = set(starts)
    while not_visited:
        start = next(iter(not_visited))
        loop = [start]
        current = start
        while True:
            if current not in starts:
                raise ValueError("Nie udało się zamknąć pętli brzegowej")
            current = starts[current]
            if current == start:
                break
            if current in loop:
                raise ValueError("Pętla brzegowa przecina samą siebie")
            loop.append(current)
        not_visited.difference_update(loop)
        loops.append(loop)

    fillers = []
    for loop in loops:
        points = mesh.vertices[loop]
        span = points.max(axis=0) - points.min(axis=0)
        if len(loop) != 3 or float(span.max()) > 0.01:
            raise ValueError("Znaleziono nieoczekiwany otwór siatki — nie będzie automatycznie łatany")
        # Krawędzie obwodu w istniejących trójkątach są skierowane przeciwnie.
        fillers.append(tuple(reversed(loop)))

    mesh.faces = np.vstack([mesh.faces, np.asarray(fillers, dtype=np.int64)])
    if not mesh.is_watertight:
        raise ValueError("Mikropętle nie zostały poprawnie zamknięte")
    return len(fillers)


def build(source: Path, destination: Path) -> tuple[int, int, float, float]:
    # Pierwszy etap jest zapisany do pliku tymczasowego, aby nadal rozpocząć
    # dokładnie od pliku wskazanego przez użytkownika.
    with tempfile.TemporaryDirectory(prefix="amberis-r27-") as temporary_directory:
        intermediate = Path(temporary_directory) / "ramka_i_esp.stl"
        build_frame_and_esp_layers(source, intermediate)
        mesh = trimesh.load(intermediate, process=True)

    mesh.update_faces(mesh.nondegenerate_faces(height=1e-7))
    mesh.remove_unreferenced_vertices()
    sealed = seal_micro_boundary_loops(mesh)
    base = to_manifold(mesh)

    # Wypełniamy dawną, szeroką i stopniowaną kieszeń do poziomu płaskiej
    # ścianki. Cylindry kończą się na grubości ścianki, więc nie tworzą nowego
    # bolca w komorze obudowy.
    fill_old = to_manifold(
        cylinder_along_wall(
            FILL_RADIUS_MM,
            CENTER_U,
            OLD_CENTER_Z,
            WALL_REFERENCE + OUTER_OVERLAP_MM,
            WALL_FILL_DEPTH_MM,
        )
    )
    fill_final = to_manifold(
        cylinder_along_wall(
            FILL_RADIUS_MM,
            CENTER_U,
            FINAL_CENTER_Z,
            WALL_REFERENCE + OUTER_OVERLAP_MM,
            WALL_FILL_DEPTH_MM,
        )
    )
    restored_wall = base + fill_old + fill_final

    # Jeden prosty otwór bez kołnierza, przechodzący przez całą grubość ścianki.
    straight_hole = to_manifold(
        cylinder_along_wall(
            STRAIGHT_HOLE_RADIUS_MM,
            CENTER_U,
            FINAL_CENTER_Z,
            WALL_REFERENCE + 0.500,
            HOLE_CUT_DEPTH_MM,
        )
    )
    result = from_manifold(restored_wall - straight_hole)

    destination.parent.mkdir(parents=True, exist_ok=True)
    result.export(destination)
    return len(result.faces), sealed, float(result.bounds[0, 2]), float(result.bounds[1, 2])


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(f"Użycie: {Path(sys.argv[0]).name} wejscie.stl wyjscie.stl")
    source, destination = map(Path, sys.argv[1:])
    triangles, sealed, z_min, z_max = build(source, destination)
    print(
        f"Zapisano {destination}: {triangles} trójkątów; zamknięto {sealed} mikropętle; "
        f"prosty otwór Ø{2 * STRAIGHT_HOLE_RADIUS_MM:.2f} mm; Z={z_min:.3f}..{z_max:.3f} mm"
    )


if __name__ == "__main__":
    main()
