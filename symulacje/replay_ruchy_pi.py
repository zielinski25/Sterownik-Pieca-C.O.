#!/usr/bin/env python3
"""Odtworzenie zleceń PI na zmierzonej trajektorii temperatury.

To nie jest symulacja pieca w pętli zamkniętej: `zd_pred` pozostaje zmierzonym
sygnałem z prawdziwego sterowania. Skrypt sprawdza wyłącznie, jak zmiana
nastaw/progów/odstępu wpłynęłaby na liczbę poleceń dla tej samej trajektorii.

Użycie:
  python3 replay_ruchy_pi.py eksport.json [--od ISO8601]
"""
import argparse
import datetime as dt
import json
import math
import statistics

LEAK = 0.30


def airflow_from_position(k, s):
    angle = min(max(float(k), 0.0), 180.0) * 100.0 / 180.0
    angle = min(angle, 90.0)
    a = min(161.0 * math.sin(math.radians(angle)) / 112.0, 1.0)
    s = min(max(float(s), 0.0), 90.0)
    d = 1.0 - 0.5 * math.cos(math.radians(s))
    return (LEAK + (1.0 - LEAK) * a) * d**3


def u_min(s_min=0):
    d = 1.0 - 0.5 * math.cos(math.radians(s_min))
    return LEAK * d**3


def u_max(k_max=180):
    a = min(161.0 * math.sin(math.radians(min(k_max, 180) * 100.0 / 180.0)) / 112.0, 1.0)
    return LEAK + (1.0 - LEAK) * a


def map_position(u, k_max=180, s_min=0):
    u = min(max(u, 0.0), 1.0)
    if u >= LEAK:
        a = min((u - LEAK) / (1.0 - LEAK) * 112.0 / 161.0, 1.0)
        k = round(math.degrees(math.asin(a)) * 180.0 / 100.0)
        return min(max(k, 0), k_max), 90
    d = (u / LEAK) ** (1.0 / 3.0)
    c = min(max(2.0 * (1.0 - d), -1.0), 1.0)
    s = round(math.degrees(math.acos(c)))
    return 0, min(max(s, s_min), 90)


def gather(path, start):
    with open(path, encoding="utf-8") as f:
        root = json.load(f)
    rows = []
    def visit(obj):
        if isinstance(obj, dict):
            if isinstance(obj.get("a"), list) and isinstance(obj.get("ts"), (int, float)):
                if "zd_pred" in obj and "zd_u" in obj:
                    if start is None or float(obj["ts"]) >= start.timestamp():
                        rows.append(obj)
                return
            for value in obj.values():
                visit(value)
    visit(root)
    rows.sort(key=lambda r: r["ts"])
    if not rows:
        raise SystemExit("Nie znaleziono próbek z ts, a, zd_pred i zd_u w podanym zakresie.")
    return rows


def replay(rows, kp=80, ti=30, threshold=10, interval_min=5,
           setpoint=52, k_max=180, s_min=0):
    lo, hi = u_min(s_min), u_max(k_max)
    u = prev_error = None
    k = s = None
    last_move = None
    outputs = []
    moves = 0
    resets = 0
    for row in rows:
        now = float(row["ts"])
        measured_k, measured_s = int(row["k"]), int(row["s"])
        pred = float(row["zd_pred"])
        if u is not None and now - previous_ts > 150:
            u = prev_error = k = s = last_move = None
            resets += 1
        previous_ts = now
        if u is None:
            u = min(max(airflow_from_position(measured_k, measured_s), lo), hi)
            prev_error = setpoint - pred
            k, s = measured_k, measured_s
        error = setpoint - pred
        gain = kp / 1000.0
        du = gain * (error - prev_error) + (gain / ti) * error
        # Firmware: conditional integration at output limits (v3.61.x).
        if (u >= hi - 1e-4 and error > 0.0) or (u <= lo + 1e-4 and error < 0.0):
            du = gain * (error - prev_error)
        u = min(max(u + du, lo), hi)
        prev_error = error
        outputs.append(u)
        target_k, target_s = map_position(u, k_max, s_min)
        if u >= hi - 1e-4:
            target_k, target_s = k_max, 90
        elif u <= lo + 1e-4:
            target_k, target_s = 0, s_min
        k_due = abs(target_k - k) >= threshold or (target_k in (0, k_max) and target_k != k)
        s_due = abs(target_s - s) >= threshold or (target_s in (s_min, 90) and target_s != s)
        if not (k_due or s_due):
            continue
        if last_move is not None and now - last_move < interval_min * 60:
            continue
        # Same one-servo priority as firmware: close flap first, open shutter first.
        if k_due and target_k < k:
            k = target_k
        elif s_due and target_s > s:
            s = target_s
        elif k_due:
            k = target_k
        else:
            s = target_s
        last_move = now
        moves += 1
    hours = (float(rows[-1]["ts"]) - float(rows[0]["ts"])) / 3600.0
    return {
        "n": len(rows), "hours": hours, "moves": moves,
        "moves_per_hour": moves / hours if hours > 0 else float("nan"),
        "output_median": statistics.median(outputs),
        "output_le_4_pct": 100.0 * sum(x <= lo + 1e-4 for x in outputs) / len(outputs),
        "output_ge_95_pct": 100.0 * sum(x >= max(0.95, hi - 1e-4) for x in outputs) / len(outputs),
        "resets": resets,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("export", help="JSON eksportu telemetryki")
    ap.add_argument("--od", default="2026-12-12T10:50:00+01:00",
                    help="lokalny początek analizy; domyślnie koniec czyszczenia")
    args = ap.parse_args()
    start = dt.datetime.fromisoformat(args.od) if args.od else None
    if start is not None and start.tzinfo is None:
        start = start.replace(tzinfo=dt.timezone(dt.timedelta(hours=1)))
    rows = gather(args.export, start)
    actual_events = sum(int(r.get("zd_ruch", 0)) != 0 for r in rows)
    span_h = (float(rows[-1]["ts"]) - float(rows[0]["ts"])) / 3600.0
    print(f"Dane: {len(rows)} próbek; {span_h:.1f} h; znaczniki zd_ruch={actual_events} "
          f"({actual_events / span_h:.2f}/h)")
    cases = [
        ("obecne 80/30, próg 10°, odstęp 5 min", dict()),
        ("Kp 60 / Ti 30", dict(kp=60)),
        ("Kp 60 / Ti 45", dict(kp=60, ti=45)),
        ("Kp 80 / Ti 60", dict(ti=60)),
        ("odstęp 10 min", dict(interval_min=10)),
        ("próg 20°", dict(threshold=20)),
        ("próg 20° + odstęp 10 min", dict(threshold=20, interval_min=10)),
    ]
    for label, options in cases:
        result = replay(rows, **options)
        print(f"{label:38s}: {result['moves']:4d} sym. poleceń, "
              f"{result['moves_per_hour']:.2f}/h; mediana u={result['output_median']:.3f}; "
              f"u≤min {result['output_le_4_pct']:.1f}%, u≥95% {result['output_ge_95_pct']:.1f}%")


if __name__ == "__main__":
    main()
