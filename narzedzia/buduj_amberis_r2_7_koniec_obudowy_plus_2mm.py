#!/usr/bin/env python3
"""Wydłuża KONIEC obudowy Amberis R2.7 o 2 mm.

Ten skrypt jest przeznaczony WYŁĄCZNIE dla modelu:
    Amberis_R2_7_obudowa_wydluzone_scianki_okna_1.5mm.stl

Uzgodniony kierunek zmiany:
* aktualny koniec obudowy: Z = 104,780 mm,
* nowy koniec obudowy:    Z = 106,780 mm.

Dno, przód, LCD oraz boczne ścianki okna pozostają na swoim miejscu.
Wydłużana jest wyłącznie końcowa część obudowy od strony dodatniego Z,
czyli za końcem ESP. Ostatnie 2 mm istniejącej geometrii są płynnie
rozciągnięte, aby siatka pozostała ciągła.

Użycie:
    python3 narzedzia/buduj_amberis_r2_7_koniec_obudowy_plus_2mm.py wejscie.stl wyjscie.stl

Obsługiwany jest binarny STL. Skrypt nie wymaga zewnętrznych bibliotek.
"""

from __future__ import annotations

import math
import struct
import sys
from pathlib import Path

CASE_END_Z_MM = 104.780
EXTRA_LENGTH_MM = 2.00
TRANSITION_LENGTH_MM = 2.00
Z_AXIS = 2


def extended_z(z: float) -> float:
    """Dodaje długość wyłącznie od końca obudowy w dodatnim kierunku Z."""
    transition_start = CASE_END_Z_MM - TRANSITION_LENGTH_MM
    if z <= transition_start:
        return z
    if z < CASE_END_Z_MM:
        factor = (z - transition_start) / TRANSITION_LENGTH_MM
        return z + EXTRA_LENGTH_MM * factor
    return z + EXTRA_LENGTH_MM


def normal_of(
    a: tuple[float, float, float],
    b: tuple[float, float, float],
    c: tuple[float, float, float],
) -> tuple[float, float, float] | None:
    """Zwraca normalną albo None dla trójkąta bez powierzchni."""
    ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    ac = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(component * component for component in normal))
    # Plik źródłowy zawiera 48 trójkątów zerowej powierzchni.
    if length < 2e-9:
        return None
    return tuple(component / length for component in normal)


def transform_vertex(vertex: tuple[float, float, float]) -> tuple[float, float, float]:
    transformed = list(vertex)
    transformed[Z_AXIS] = extended_z(transformed[Z_AXIS])
    return tuple(transformed)


def build(source: Path, destination: Path) -> tuple[int, int]:
    data = source.read_bytes()
    if len(data) < 84:
        raise ValueError("Plik jest za krótki, aby był binarnym STL")

    source_triangles = struct.unpack_from("<I", data, 80)[0]
    expected_size = 84 + source_triangles * 50
    if len(data) != expected_size:
        raise ValueError(
            f"Wejście nie jest poprawnym binarnym STL: {len(data)} B, "
            f"oczekiwano {expected_size} B"
        )

    records = bytearray()
    written = skipped = 0
    for triangle_index in range(source_triangles):
        offset = 84 + triangle_index * 50
        coordinates = struct.unpack_from("<9f", data, offset + 12)
        vertices = tuple(
            transform_vertex((coordinates[index], coordinates[index + 1], coordinates[index + 2]))
            for index in range(0, 9, 3)
        )
        normal = normal_of(*vertices)
        if normal is None:
            skipped += 1
            continue
        records.extend(struct.pack("<12f", *normal, *vertices[0], *vertices[1], *vertices[2]))
        records.extend(data[offset + 48 : offset + 50])
        written += 1

    header = b"Amberis R2.7; case end extended +2.00 mm beyond ESP"
    output = bytearray(header.ljust(80, b" ")[:80])
    output.extend(struct.pack("<I", written))
    output.extend(records)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(output)
    return written, skipped


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(f"Użycie: {Path(sys.argv[0]).name} wejscie.stl wyjscie.stl")
    source, destination = map(Path, sys.argv[1:])
    triangles, skipped = build(source, destination)
    print(f"Zapisano {destination}: {triangles} trójkątów; pominięto {skipped} zerowych trójkątów źródła")


if __name__ == "__main__":
    main()
