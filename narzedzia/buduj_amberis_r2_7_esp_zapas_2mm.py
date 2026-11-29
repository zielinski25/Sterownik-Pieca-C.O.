#!/usr/bin/env python3
"""Wydłuża tylną komorę obudowy Amberis R2.7 o 2 mm.

Ten skrypt jest przeznaczony WYŁĄCZNIE dla modelu:
    Amberis_R2_7_obudowa_wydluzone_scianki_okna_1.5mm.stl

Pomiary z binarnej siatki wskazanego modelu:
* oś głębokości komory: Y,
* płaska wewnętrzna ściana za elektroniką: Y = 64,387 mm,
* zewnętrzny tył obudowy: w pobliżu Y = 70,037 mm.

Ściana wewnętrzna i cała geometria za nią są przesuwane o +2,00 mm
w osi Y. Pomiędzy Y=62,387 a Y=64,387 mm następuje płynne rozciągnięcie
materiału. Dzięki temu otwór LCD oraz przód obudowy nie są zmieniane,
a komora za elektroniką robi się o 2,00 mm głębsza.

Użycie:
    python3 narzedzia/buduj_amberis_r2_7_esp_zapas_2mm.py wejscie.stl wyjscie.stl

Obsługiwany jest binarny STL. Skrypt nie wymaga zewnętrznych bibliotek.
"""

from __future__ import annotations

import math
import struct
import sys
from pathlib import Path

# Wartość odczytana z płaskiej wewnętrznej powierzchni modelu źródłowego:
# dwa trójkąty o łącznej powierzchni 1265,30 mm² leżą na Y=64,387 mm.
INNER_REAR_Y_MM = 64.387
EXTRA_CLEARANCE_MM = 2.00
TRANSITION_DEPTH_MM = 2.00
Y_AXIS = 1


def extended_y(y: float) -> float:
    """Przesuwa tylną ścianę i zachowuje niezmieniony przód obudowy."""
    if y >= INNER_REAR_Y_MM:
        return y + EXTRA_CLEARANCE_MM
    transition_start = INNER_REAR_Y_MM - TRANSITION_DEPTH_MM
    if y > transition_start:
        factor = (y - transition_start) / TRANSITION_DEPTH_MM
        return y + EXTRA_CLEARANCE_MM * factor
    return y


def normal_of(
    a: tuple[float, float, float],
    b: tuple[float, float, float],
    c: tuple[float, float, float],
) -> tuple[float, float, float] | None:
    """Zwraca normalną albo None dla trójkąta bez powierzchni.

    Plik wejściowy ma 48 trójkątów zerowej powierzchni (powtórzony wierzchołek).
    Nie wnoszą materiału do modelu, więc przy eksporcie są bezpiecznie pomijane.
    """
    ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    ac = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(component * component for component in normal))
    if length < 2e-9:
        return None
    return tuple(component / length for component in normal)


def transform_vertex(vertex: tuple[float, float, float]) -> tuple[float, float, float]:
    transformed = list(vertex)
    transformed[Y_AXIS] = extended_y(transformed[Y_AXIS])
    return tuple(transformed)


def build(source: Path, destination: Path) -> int:
    data = source.read_bytes()
    if len(data) < 84:
        raise ValueError("Plik jest za krótki, aby był binarnym STL")

    triangles = struct.unpack_from("<I", data, 80)[0]
    expected_size = 84 + triangles * 50
    if len(data) != expected_size:
        raise ValueError(
            f"Wejście nie jest poprawnym binarnym STL: {len(data)} B, "
            f"oczekiwano {expected_size} B"
        )

    records = bytearray()
    written_triangles = 0
    skipped_degenerate = 0
    for triangle_index in range(triangles):
        offset = 84 + triangle_index * 50
        coordinates = struct.unpack_from("<9f", data, offset + 12)
        vertices = tuple(
            transform_vertex((coordinates[index], coordinates[index + 1], coordinates[index + 2]))
            for index in range(0, 9, 3)
        )
        normal = normal_of(*vertices)
        if normal is None:
            skipped_degenerate += 1
            continue
        records.extend(struct.pack("<12f", *normal, *vertices[0], *vertices[1], *vertices[2]))
        records.extend(data[offset + 48 : offset + 50])
        written_triangles += 1

    header = b"Amberis R2.7; rear electronics clearance extended 2.00 mm"
    output = bytearray(header.ljust(80, b" ")[:80])
    output.extend(struct.pack("<I", written_triangles))
    output.extend(records)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(output)
    print(f"Pominięto {skipped_degenerate} zerowych trójkątów z pliku źródłowego")
    return written_triangles


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(f"Użycie: {Path(sys.argv[0]).name} wejscie.stl wyjscie.stl")
    source, destination = map(Path, sys.argv[1:])
    count = build(source, destination)
    print(f"Zapisano {destination}: {count} trójkątów")


if __name__ == "__main__":
    main()
