"""Text normalisation shared by ingest (S1) and quote verification (S3).

Both sides of a quote check must be cleaned the same way, otherwise a curly
apostrophe or a non-breaking space makes a real quote look fake.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata

_QUOTES = {"‘": "'", "’": "'", "‚": "'", "‛": "'", "′": "'",
           "“": '"', "”": '"', "„": '"', "″": '"', "«": '"', "»": '"'}
_DASHES = {"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "―": "-", "−": "-"}
_INVISIBLE = re.compile(r"[­​‌‍﻿]")
_SPACES = re.compile(r"\s+")


def normalise(text: str) -> str:
    """NFKC, straight quotes, plain dashes, no invisible characters, single spaces."""
    text = unicodedata.normalize("NFKC", text)
    text = _INVISIBLE.sub("", text)
    text = text.translate(str.maketrans({**_QUOTES, **_DASHES}))
    text = text.replace("…", "...")
    return _SPACES.sub(" ", text).strip()


def clean_document(text: str) -> str:
    """Light clean for stored source text: keep paragraphs, drop junk whitespace."""
    text = unicodedata.normalize("NFKC", text)
    text = _INVISIBLE.sub("", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [_SPACES.sub(" ", ln).strip() for ln in text.split("\n")]
    out, blank = [], 0
    for ln in lines:
        if ln:
            out.append(ln); blank = 0
        elif blank == 0:
            out.append(""); blank = 1
    return "\n".join(out).strip() + "\n"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
