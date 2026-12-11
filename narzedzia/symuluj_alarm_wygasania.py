#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline-Symulacja reguły 3.58.43 na eksporcie RTDB.

Warunek jak w firmware: PI, zd.u >= próg, kocioł poniżej zadanej i zd.v <= 0
przez dolozMin; reset po osiągnięciu zadanej lub u < 70% przez 10 minut.
Braki danych i przerwy przerywają ciągły warunek.

Jeśli eksport nie zawiera trybu/setpointu albo ma duże luki w zd_u, symulacja
nie może stanowić pełnego dowodu braku prawdziwego epizodu.
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import math
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass
class Row:
    ts: int
    temp: float | None
    air: float | None
    trend: float | None
    setpoint: float | None
    pi_mode: bool | None


def walk(node: Any) -> Iterable[dict[str, Any]]:
    if isinstance(node, dict):
        if "ts" in node and "a" in node:
            yield node
        else:
            for value in node.values():
                yield from walk(value)


def number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    x = float(value)
    return x if math.isfinite(x) else None


def load(path: Path) -> list[Row]:
    data = json.loads(path.read_text(encoding="utf-8"))
    raw: dict[int, dict[str, Any]] = {}
    for item in walk(data):
        try:
            ts = int(item["ts"])
        except (TypeError, ValueError):
            continue
        raw[ts] = item
    items = [raw[ts] for ts in sorted(raw)]
    rows: list[Row] = []
    for item in items:
        a, age = item.get("a"), item.get("age")
        temp = number(a[2]) / 10 if isinstance(a, list) and len(a) > 2 else None
        q, sim = item.get("q"), item.get("sim")
        age_temp = age[2] if isinstance(age, list) and len(age) > 2 else None
        quality = ((int(q) >> 4) & 3) if isinstance(q, (int, float)) and q >= 0 else 3
        if (temp is None or not 10 <= temp <= 99 or not isinstance(age_temp, int)
                or not 0 <= age_temp < 60 or quality >= 2 or sim != 0):
            temp = None
        # Firmware telemetry zd_u stores whole-percent output. New builds may
        # additionally export zd_v; on older logs derive it from zd_tf below.
        air = number(item.get("zd_u"))
        trend = number(item.get("zd_v"))
        # There is no guaranteed PI mode or setpoint in the legacy archive schema.
        mode = item.get("trybRegSerw")
        pi_mode = bool(mode == 2) if isinstance(mode, (int, float)) else (True if air is not None else None)
        setpoint = number(item.get("temperatura_zadana_serwo", item.get("tempZadServo")))
        rows.append(Row(int(item["ts"]), temp, air, trend, setpoint, pi_mode))

    # Rebuild firmware-like 30-minute linear trend from zd_tf for archived
    # firmware that did not persist zd_v. Never bridge a >90-second telemetry gap.
    for i, row in enumerate(rows):
        if row.trend is not None:
            continue
        window = rows[max(0, i - 30):i + 1]
        if len(window) < 10 or any(window[j].ts - window[j-1].ts > 90 for j in range(1, len(window))):
            continue
        ys = [number(raw.get("zd_tf")) for raw in items[max(0, i - 30):i + 1]]
        if len(ys) != len(window) or any(y is None for y in ys):
            continue
        n = len(ys)
        xs = list(range(n))
        sx, sy = sum(xs), sum(ys)
        sxx, sxy = sum(x*x for x in xs), sum(x*y for x, y in zip(xs, ys))
        den = n*sxx-sx*sx
        if den > 0:
            trend = (n*sxy-sx*sy)/den*60
            if n < 31:
                trend *= n/31
            row.trend = trend
    return rows


def fmt(ts: int, zone: dt.tzinfo) -> str:
    return dt.datetime.fromtimestamp(ts, zone).strftime("%Y-%m-%d %H:%M:%S %Z")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("exports", nargs="+", type=Path)
    ap.add_argument("--air", type=int, default=90)
    ap.add_argument("--minutes", type=int, default=30)
    ap.add_argument("--timezone", default="Europe/Warsaw")
    args = ap.parse_args()
    try:
        from zoneinfo import ZoneInfo
        zone = ZoneInfo(args.timezone)
    except Exception as exc:
        ap.error(f"nieznana strefa {args.timezone}: {exc}")
    for path in args.exports:
        rows = load(path)
        if not rows:
            print(f"{path}: brak rekordów")
            continue
        air = [r.air for r in rows if r.air is not None]
        thresholds = sum(x >= args.air for x in air)
        complete = [r for r in rows if r.air is not None and r.temp is not None and r.trend is not None and r.setpoint is not None and r.pi_mode is not None]
        run = 0
        longest = 0
        candidates: list[Row] = []
        prev: Row | None = None
        for row in rows:
            valid = (row.air is not None and row.temp is not None and row.trend is not None
                     and row.setpoint is not None and row.pi_mode is True)
            cond = valid and row.air >= args.air and row.temp < row.setpoint and row.trend <= 0
            if prev is not None and row.ts-prev.ts > 90:
                run = 0
            if cond:
                run += 1
                longest = max(longest, run)
                if run == args.minutes + 1:
                    candidates.append(row)
            else:
                run = 0
            prev = row
        print(f"\n{path}")
        print(f"  records={len(rows)}; {fmt(rows[0].ts, zone)} — {fmt(rows[-1].ts, zone)}")
        print(f"  zd_u available={len(air)}/{len(rows)}; zd_u >= {args.air}%={thresholds}; max={max(air) if air else 'n/a'}")
        print(f"  all condition inputs present (incl. mode/setpoint)={len(complete)}/{len(rows)}")
        print(f"  longest qualifying uninterrupted run={max(0,longest-1)} min; simulated notifications={len(candidates)}")
        for row in candidates:
            print(f"    {fmt(row.ts, zone)} u={row.air:.0f}% boiler={row.temp:.1f}C set={row.setpoint:.1f}C trend={row.trend:.2f}C/h")
        if not candidates:
            if not complete:
                print("  result: exact rule is NOT fully replayable from this export (setpoint/mode missing and/or required telemetry sparse); no trigger can be confirmed.")
            else:
                print("  result: no warning triggered on fully observed rows; this does not establish absence of a real episode where telemetry is missing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
