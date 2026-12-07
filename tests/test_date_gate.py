from datetime import date
from src.ingest import date_gate

EV = {"openai722": date(2026, 10, 6), "alpoge": date(2026, 11, 20)}

def test_before_event_rejected():
    assert "predates" in date_gate({"date": "2026-09-17", "event_tags": "openai722"}, EV)

def test_same_day_ok():
    assert date_gate({"date": "2026-11-20", "event_tags": "alpoge"}, EV) is None

def test_joint_tag_uses_earliest_event():
    assert date_gate({"date": "2026-10-10", "event_tags": "openai722;alpoge"}, EV) is None

def test_unknown_tag():
    assert "unknown" in date_gate({"date": "2026-10-10", "event_tags": "gpt6"}, EV)
