#!/usr/bin/env python3
"""Scal eksport RTDB telemetrii minutowej i dziennika nastaw.

Odczytuje pełny eksport JSON Firebase albo samą gałąź telemetryki; historię
nastaw może dostać z tego samego pliku lub osobnego --settings-json. Wynik
zawiera oryginalne rekordy telemetrii z polem settings_at_sample oraz osobną
listę setting_events. Domyślnie zapisuje wyłącznie do /tmp.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


def _object(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _find_piec_root(root: Any) -> dict[str, Any]:
    obj = _object(root)
    if isinstance(obj.get("piec"), dict):
        return obj["piec"]
    return obj


def _telemetry_tree(root: Any) -> dict[str, Any]:
    obj = _find_piec_root(root)
    telemetry = _object(obj.get("telemetry"))
    if telemetry:
        one_minute = _object(telemetry.get("1m"))
        versioned = _object(one_minute.get("v1"))
        if versioned:
            return versioned
        if one_minute:
            return one_minute
        return telemetry
    # Pozwól podać bezpośredni eksport /piec/telemetry/1m/v1.
    return obj


def _settings_tree(root: Any) -> dict[str, Any]:
    obj = _find_piec_root(root)
    settings = obj.get("ustawienia_log")
    if isinstance(settings, dict):
        return settings
    # Obsłuż też eksport samej ścieżki /piec/ustawienia_log, gdzie katalogi
    # dni są na najwyższym poziomie zamiast pod kluczem "ustawienia_log".
    if obj and all(isinstance(value, dict) for value in obj.values()) and all(
        key == "bez-czasu" or re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(key))
        for key in obj
    ):
        return obj
    return {}


def _walk_telemetry(node: Any, path: tuple[str, ...] = ()) -> Iterator[dict[str, Any]]:
    if not isinstance(node, dict):
        return
    if isinstance(node.get("ts"), (int, float)) and isinstance(node.get("a"), list):
        row = copy.deepcopy(node)
        row.setdefault("id", "/".join(path))
        yield row
        return
    for key, value in node.items():
        if isinstance(value, dict):
            yield from _walk_telemetry(value, path + (str(key),))


def _events_from_tree(tree: dict[str, Any]) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for day, children in tree.items():
        if not isinstance(children, dict):
            continue
        for key, value in children.items():
            if not isinstance(value, dict):
                continue
            event = copy.deepcopy(value)
            event.setdefault("event_id", str(key))
            event.setdefault("day", str(day))
            event["ts"] = int(event.get("ts") or 0)
            event.setdefault("kind", "change")
            events.append(event)
    # seq por boot zachowuje kolejność zdarzeń o tej samej sekundzie.
    events.sort(key=lambda e: (
        int(e.get("ts") or 0),
        str(e.get("boot_id") or ""),
        int(e.get("seq") or 0),
        str(e.get("event_id") or ""),
    ))
    return events


def _parse_instant(text: str | None) -> int | None:
    if not text:
        return None
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError(f"Czas musi zawierać strefę UTC/offset: {text!r}")
    return int(value.astimezone(timezone.utc).timestamp())


def _apply_event(state: dict[str, Any], event: dict[str, Any]) -> bool:
    kind = event.get("kind", "change")
    if kind == "snapshot":
        snapshot = event.get("config")
        if isinstance(snapshot, dict):
            state.clear()
            state.update(snapshot)
            return True
        return False
    field = event.get("pole")
    if isinstance(field, str) and "wartosc" in event:
        state[field] = event["wartosc"]
    return False


def combine(root: Any, settings_root: Any | None = None,
            from_ts: int | None = None, to_ts: int | None = None) -> dict[str, Any]:
    telemetry_tree = _telemetry_tree(root)
    raw_rows = list(_walk_telemetry(telemetry_tree))
    if not raw_rows:
        raise ValueError("Nie znaleziono próbek telemetrycznych (rekord powinien mieć ts i a[]).")

    source_settings = settings_root if settings_root is not None else root
    events = _events_from_tree(_settings_tree(source_settings))
    rows = [r for r in raw_rows
            if (from_ts is None or int(r["ts"]) >= from_ts)
            and (to_ts is None or int(r["ts"]) <= to_ts)]
    rows.sort(key=lambda r: (int(r["ts"]), str(r.get("id", ""))))

    # Do odtworzenia stanu na początku wybranego zakresu potrzebne są również
    # zdarzenia sprzed zakresu; eksport zachowuje je w setting_events.
    state: dict[str, Any] = {}
    baseline_known = False
    event_index = 0
    joined: list[dict[str, Any]] = []
    for row in rows:
        sample_ts = int(row["ts"])
        while event_index < len(events) and int(events[event_index].get("ts") or 0) <= sample_ts:
            event = events[event_index]
            if int(event.get("ts") or 0) > 0:
                baseline_known = _apply_event(state, event) or baseline_known
            event_index += 1
        out = copy.deepcopy(row)
        out["settings_at_sample"] = copy.deepcopy(state) if state else None
        out["settings_baseline_known"] = baseline_known
        joined.append(out)

    if from_ts is None and to_ts is None:
        output_events = events
    else:
        output_events = [e for e in events if int(e.get("ts") or 0) == 0
                         or (from_ts is None or int(e.get("ts") or 0) >= from_ts)
                         and (to_ts is None or int(e.get("ts") or 0) <= to_ts)]
        # Zostaw pełną ścieżkę od ostatniego snapshotu do początku okna.
        if from_ts is not None:
            prior = [e for e in events if 0 < int(e.get("ts") or 0) < from_ts]
            last_snapshot_index = max((i for i, e in enumerate(prior)
                                       if e.get("kind") == "snapshot"), default=-1)
            output_events = prior[last_snapshot_index:] + output_events
            output_events.sort(key=lambda e: (
                int(e.get("ts") or 0), str(e.get("boot_id") or ""),
                int(e.get("seq") or 0), str(e.get("event_id") or "")))

    known_ts = [int(r["ts"]) for r in rows]
    return {
        "schema": "telemetry-settings-export/v1",
        "time_basis": "ts is UTC epoch seconds; local time is a presentation concern",
        "range_utc": {
            "from_epoch_s": from_ts,
            "to_epoch_s": to_ts,
            "first_sample_epoch_s": min(known_ts) if known_ts else None,
            "last_sample_epoch_s": max(known_ts) if known_ts else None,
        },
        "telemetry_count": len(joined),
        "settings_event_count": len(output_events),
        "settings_baseline_present": any(e.get("kind") == "snapshot" for e in events),
        "telemetry": joined,
        "setting_events": output_events,
        "settings_events_without_trusted_time": [e for e in output_events if int(e.get("ts") or 0) == 0],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("firebase_json", type=Path, help="Eksport JSON Firebase (zapisany lokalnie, np. w /tmp)")
    parser.add_argument("--settings-json", type=Path,
                        help="Opcjonalny osobny eksport gałęzi /piec/ustawienia_log")
    parser.add_argument("--from", dest="from_time", help="Początek w ISO-8601 ze strefą, np. 2026-12-01T00:00:00+01:00")
    parser.add_argument("--to", dest="to_time", help="Koniec w ISO-8601 ze strefą")
    parser.add_argument("--output", type=Path, default=Path("/tmp/telemetria_z_nastawami.json"),
                        help="Ścieżka wyniku; domyślnie /tmp/telemetria_z_nastawami.json")
    args = parser.parse_args()

    try:
        source = json.loads(args.firebase_json.read_text(encoding="utf-8"))
        settings = None
        if args.settings_json:
            settings = json.loads(args.settings_json.read_text(encoding="utf-8"))
        result = combine(source, settings, _parse_instant(args.from_time), _parse_instant(args.to_time))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Próbki telemetrii: {result['telemetry_count']}; zdarzenia nastaw: {result['settings_event_count']}")
    print(f"Snapshot początkowy: {'jest' if result['settings_baseline_present'] else 'BRAK — nastawy przed pierwszą zmianą nieznane'}")
    print(f"Zapisano: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
