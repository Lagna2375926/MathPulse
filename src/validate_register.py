"""Check the hand-made data files before the pipeline runs.

Errors stop the pipeline; warnings are TODOs for the team.
    python -m src.validate_register
"""
from __future__ import annotations

import csv
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CFG = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
E = CFG["enums"]

def rows(name):
    return list(csv.DictReader((DATA / name).open(encoding="utf-8")))

def main() -> int:
    errors, warns = [], []
    sources, people, voices = rows("sources.csv"), rows("people.csv"), rows("expected_voices.csv")
    pids = {p["person_id"] for p in people}
    events = {k: date.fromisoformat(v) for k, v in CFG["events"].items()}

    ids = [s["source_id"] for s in sources]
    if len(ids) != len(set(ids)):
        errors.append("duplicate source_id")
    for s in sources:
        sid = s["source_id"]
        for col in ("title", "url", "date", "platform", "source_type", "event_tags", "text_origin"):
            if not s[col].strip():
                errors.append(f"{sid}: empty {col}")
        for col, enum in (("platform", "platform"), ("source_type", "source_type"), ("text_origin", "text_origin")):
            if s[col] and s[col] not in E[enum]:
                errors.append(f"{sid}: {col}='{s[col]}' not in {E[enum]}")
        for col in ("editorial", "paywalled", "date_confirmed"):
            if s[col] not in ("true", "false"):
                errors.append(f"{sid}: {col} must be true/false")
        try:
            d = date.fromisoformat(s["date"])
            tags = [t.strip() for t in s["event_tags"].split(";")]
            bad = [t for t in tags if t not in events]
            if bad:
                errors.append(f"{sid}: unknown event tag {bad}")
            elif d < min(events[t] for t in tags):
                errors.append(f"{sid}: dated {d}, before its event (date gate)")
        except ValueError:
            errors.append(f"{sid}: bad date '{s['date']}'")
        if s["author_person_id"] and s["author_person_id"] not in pids:
            errors.append(f"{sid}: author_person_id {s['author_person_id']} not in people.csv")
        if s["date_confirmed"] == "false":
            warns.append(f"{sid}: date not confirmed")
        if "TODO" in s["notes"]:
            warns.append(f"{sid}: {s['notes']}")
        if s["paywalled"] == "true" and s["text_origin"] != "abstract_only":
            errors.append(f"{sid}: paywalled source must use text_origin=abstract_only")

    for p in people:
        pid = p["person_id"]
        if p["person_class"] not in E["person_class"]:
            errors.append(f"{pid}: person_class '{p['person_class']}' not allowed")
        if p["coi"] not in E["coi"]:
            errors.append(f"{pid}: coi '{p['coi']}' not allowed")
        for a in filter(None, p["math_areas"].split(";")):
            if a not in CFG["taxonomy"]["areas"]:
                errors.append(f"{pid}: area '{a}' not in taxonomy")
        if p["person_class"] in ("mathematician", "adjacent_academic") and (p["evidence_url"] in ("", "TODO")):
            warns.append(f"{pid}: {p['person_class']} needs evidence_url before it counts (P1)")
        if p["person_class"] != "organisation" and not p["verified_by"]:
            warns.append(f"{pid}: not yet verified by a team member")

    for v in voices:
        if v["source_id"] not in ids:
            errors.append(f"expected_voices: unknown source {v['source_id']}")
        if v["person_id"] not in pids:
            errors.append(f"expected_voices: unknown person {v['person_id']}")

    n_math = sum(1 for p in people if p["person_class"] == "mathematician")
    print(f"sources={len(sources)} people={len(people)} mathematicians(suggested)={n_math} expected_voices={len(voices)}")
    print(f"by event: openai722={sum('openai722' in s['event_tags'] for s in sources)} alpoge={sum('alpoge' in s['event_tags'] for s in sources)}")
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"\n{len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
