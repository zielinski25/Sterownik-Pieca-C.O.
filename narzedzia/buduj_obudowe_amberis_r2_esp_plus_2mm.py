#!/usr/bin/env python3
"""Wydłuża dół obudowy Amberis R2 o 2 mm.

Model źródłowy ma wewnętrzne dno na osi Z = 3,50 mm, niemal stykające
się z dolną stroną modelu ESP. Ten skrypt przesuwa dół oraz dno komory
o 2,00 mm w kierunku ujemnego Z. Przejście między Z=3,50 a Z=5,50 mm
jest płynnie rozciągane, dlatego siatka pozostaje zamknięta, a wszystkie
cechy związane z panelem LCD (znajdujące się wyżej) pozostają bez zmian.

Użycie:
    python3 narzedzia/buduj_obudowe_amberis_r2_esp_plus_2mm.py \
      wejscie.stl wyjscie.stl

Obsługiwany jest binarny STL. Skrypt nie wymaga zewnętrznych bibliotek.
"""

from __future__ import annotations

import math
import struct
import sys
from pathlib import Path

INNER_FLOOR_Z_MM = 3.50
EXTRA_CLEARANCE_MM = 2.00
TRANSITION_HEIGHT_MM = 2.00


def extended_z(z: float) -> float:
    """Zachowuje górę obudowy i przesuwa jej dolną część o 2 mm."""
    if z <= INNER_FLOOR_Z_MM:
        return z - EXTRA_CLEARANCE_MM
    transition_end = INNER_FLOOR_Z_MM + TRANSITION_HEIGHT_MM
    if z < transition_end:
        factor = (transition_end - z) / TRANSITION_HEIGHT_MM
        return z - EXTRA_CLEARANCE_MM * factor
    return z


def normal_of(a: tuple[float, float, float], b: tuple[float, float, float], c: tuple[float, float, float]) -> tuple[float, float, float]:
    """Zwraca jednostkową normalną zachowując kolejność wierzchołków STL."""
    ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    ac = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    n = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
    if length == 0:
        raise ValueError("Degeneracyjny trójkąt po wydłużeniu obudowy")
    return (n[0] / length, n[1] / length, n[2] / length)


def transform_vertex(vertex: tuple[float, float, float]) -> tuple[float, float, float]:
    return (vertex[0], vertex[1], extended_z(vertex[2]))


def build(source: Path, destination: Path) -> int:
    data = source.read_bytes()
    if len(data) < 84:
        raise ValueError("Plik jest za krótki, aby był binarnym STL")

    triangles = struct.unpack_from("<I", data, 80)[0]
    expected_size = 84 + 50 * triangles
    if len(data) != expected_size:
        raise ValueError(
            f"Wejście nie jest poprawnym binarnym STL: {len(data)} B, "
            f"oczekiwano {expected_size} B"
        )

    header = b"Amberis R2 full housing; bottom extended 2.00 mm for ESP clearance"
    header = header.ljust(80, b" ")[:80]
    output = bytearray(header)
    output.extend(struct.pack("<I", triangles))

    for triangle_index in range(triangles):
        offset = 84 + triangle_index * 50
        coordinates = struct.unpack_from("<9f", data, offset + 12)
        vertices = tuple(
            transform_vertex((coordinates[i], coordinates[i + 1], coordinates[i + 2]))
            for i in range(0, 9, 3)
        )
        normal = normal_of(*vertices)
        attribute = data[offset + 48 : offset + 50]
        output.extend(struct.pack("<12f", *normal, *vertices[0], *vertices[1], *vertices[2]))
        output.extend(attribute)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(output)
    return triangles


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(f"Użycie: {Path(sys.argv[0]).name} wejscie.stl wyjscie.stl")
    source, destination = map(Path, sys.argv[1:])
    count = build(source, destination)
    print(f"Zapisano {destination}: {count} trójkątów")


if __name__ == "__main__":
    main()
