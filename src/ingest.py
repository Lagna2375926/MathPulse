"""S1 Ingest: get clean text for every source, apply the date gate.

For each row of data/sources.csv:
  1. date gate: a source dated before its event is rejected (-> data/rejected.csv)
  2. text: data/manual_text/<sid>.txt if present, else fetch (YouTube transcript, PDF, web page)
  3. clean the text, save data/text/<sid>.txt, record sha256 + fetched_at in data/text/index.csv

Usage:
    python -m src.ingest              # all sources not yet ingested
    python -m src.ingest --force      # redo everything
    python -m src.ingest --only S012 S033
    python -m src.ingest --offline    # no network: manual_text and existing text only
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

import yaml

from src.textnorm import clean_document, sha256

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TEXT, MANUAL = DATA / "text", DATA / "manual_text"
CFG = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
MANUAL_ONLY_HOSTS = ("x.com", "twitter.com", "nature.com")
INDEX_COLS = ["source_id", "status", "method", "chars", "sha256", "fetched_at", "note"]


def event_dates() -> dict[str, date]:
    return {k: date.fromisoformat(v) for k, v in CFG["events"].items()}


def date_gate(row: dict, events: dict[str, date]) -> str | None:
    """Return a rejection reason if the source predates any event it is tagged with."""
    d = date.fromisoformat(row["date"])
    for tag in row["event_tags"].split(";"):
        tag = tag.strip()
        if tag not in events:
            return f"unknown event tag '{tag}'"
    earliest = min(events[t.strip()] for t in row["event_tags"].split(";"))
    if d < earliest:
        return f"predates event ({row['date']} < {earliest})"
    return None


def youtube_id(url: str) -> str | None:
    m = re.search(r"(?:youtu\.be/|v=|/embed/|/shorts/)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else None


def fetch_youtube(url: str) -> str:
    from youtube_transcript_api import YouTubeTranscriptApi
    vid = youtube_id(url)
    if hasattr(YouTubeTranscriptApi, "get_transcript"):
        return " ".join(p["text"] for p in YouTubeTranscriptApi.get_transcript(vid, languages=["en", "en-US", "en-GB"]))
    return " ".join(s.text for s in YouTubeTranscriptApi().fetch(vid, languages=["en", "en-US", "en-GB"]))


def fetch_pdf(url: str) -> str:
    import httpx
    from pypdf import PdfReader
    if "arxiv.org/abs/" in url:
        url = url.replace("/abs/", "/pdf/")
    r = httpx.get(url, headers={"User-Agent": CFG["ingest"]["user_agent"]}, timeout=60, follow_redirects=True)
    r.raise_for_status()
    return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(r.content)).pages)


def fetch_web(url: str) -> str:
    import trafilatura
    html = trafilatura.fetch_url(url)
    if not html:
        raise ValueError("download failed")
    text = trafilatura.extract(html, include_comments=False, include_tables=False)
    if not text:
        raise ValueError("no main text found")
    return text


def get_text(row: dict, offline: bool) -> tuple[str, str, str]:
    """Return (method, status, raw_text)."""
    sid, url = row["source_id"], row["url"].strip()
    manual = MANUAL / f"{sid}.txt"
    if manual.exists() and manual.read_text(encoding="utf-8").strip():
        return "manual", "ok", manual.read_text(encoding="utf-8")
    if offline:
        return "none", "needs_text", ""
    if any(h in url for h in MANUAL_ONLY_HOSTS) or row["text_origin"] in ("manual_paste", "abstract_only"):
        return "skip", "needs_manual_paste", ""
    try:
        if "youtu" in url and youtube_id(url):
            return "youtube", "ok", fetch_youtube(url)
        if url.lower().endswith(".pdf") or "arxiv.org/" in url:
            return "pdf", "ok", fetch_pdf(url)
        return "web", "ok", fetch_web(url)
    except Exception as e:
        return "error", f"failed: {type(e).__name__}: {str(e)[:100]}", ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    TEXT.mkdir(parents=True, exist_ok=True); MANUAL.mkdir(parents=True, exist_ok=True)
    events = event_dates()

    rows = list(csv.DictReader((DATA / "sources.csv").open(encoding="utf-8")))
    if a.only:
        rows = [r for r in rows if r["source_id"] in set(a.only)]

    index_path = TEXT / "index.csv"
    index = {r["source_id"]: r for r in csv.DictReader(index_path.open(encoding="utf-8"))} if index_path.exists() else {}
    rejected_new = []
    min_chars = CFG["ingest"]["min_chars"]

    for row in rows:
        sid = row["source_id"]
        reason = date_gate(row, events)
        if reason:
            rejected_new.append({"url": row["url"], "title": row["title"], "reason": reason})
            index[sid] = {"source_id": sid, "status": "rejected", "method": "", "chars": 0, "sha256": "", "fetched_at": "", "note": reason}
            print(f"{sid} REJECTED  {reason}")
            continue
        out = TEXT / f"{sid}.txt"
        if out.exists() and not (a.force or a.only):
            continue
        method, status, raw = get_text(row, a.offline)
        note = ""
        if raw:
            text = clean_document(raw)
            if len(text) < min_chars and method != "manual":
                status, note = "too_short", "check manually"
            out.write_text(text, encoding="utf-8")
            index[sid] = {"source_id": sid, "status": status, "method": method, "chars": len(text),
                          "sha256": sha256(text), "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "note": note}
        else:
            index[sid] = {"source_id": sid, "status": status, "method": method, "chars": 0, "sha256": "", "fetched_at": "", "note": note}
        print(f"{sid} {method:8} {status:22} {index[sid]['chars']:>7} chars")
        if method in ("web", "pdf", "youtube"):
            time.sleep(CFG["ingest"]["request_delay_s"])

    with index_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=INDEX_COLS); w.writeheader()
        w.writerows(sorted(index.values(), key=lambda r: r["source_id"]))

    if rejected_new:
        rej = DATA / "rejected.csv"
        existing = {r["url"] for r in csv.DictReader(rej.open(encoding="utf-8"))}
        with rej.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["url", "title", "reason"])
            w.writerows(r for r in rejected_new if r["url"] not in existing)

    todo = [s for s, r in index.items() if r["status"] not in ("ok", "rejected")]
    ok = sum(1 for r in index.values() if r["status"] == "ok")
    msg = f"S1 ingest: {ok} with text, {len(todo)} need text, {sum(1 for r in index.values() if r['status']=='rejected')} rejected"
    print("\n" + msg)
    if todo:
        print("Paste text into data/manual_text/<id>.txt for:", ", ".join(sorted(todo)))
    (ROOT / "out").mkdir(exist_ok=True)
    with (ROOT / "out" / "run_log.txt").open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {msg}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
