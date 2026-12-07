# How mathematicians react to AI-generated mathematics

HCLTech AI Hackathon, IIT Jodhpur, 07-Dec-2026. Use case: *Future of Mathematics in the World of AI*.

We analyse public commentary on two events:
- **OpenAI's release of 722 AI-generated manuscripts** (06-Oct-2026)
- **Levent Alpöge's claimed proof of the Riemann Hypothesis with Claude** (20-Nov-2026)

For each source we record who said it (mathematician or not), how credible the source is, the sentiment, and which areas of mathematics they say are affected. Every claim links back to a quote.

## Requirements covered
| # | Requirement | Where |
|---|---|---|
| R1 | Sentiment among mathematicians, reported separately from others | `src/aggregate.py`, app tab "Sentiment" |
| R2 | Areas impacted / not impacted / contested, with counts and strongest quote | `src/aggregate.py`, app tab "Impact" |
| R3 | Browse sources and authors (stretch) | app tab "Sources" |

## Setup
```bash
git clone <repo-url> && cd math-ai-sentiment
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env    # then add ONE API key
```

## Run
```bash
python -m src.validate_register   # check sources.csv / people.csv (errors stop, warnings = TODO)
python -m src.ingest              # S1: date gate + text -> data/text/<id>.txt (+ index.csv)
pytest -q                         # tests
```
If ingest can't get a page (paywall, X post, video), paste the public text into `data/manual_text/<id>.txt` and run it again. `data/text/index.csv` lists what's missing.

## Data
| File | What it is |
|---|---|
| `data/sources.csv` | 34 documents: url, date, platform, source type, editorial, event, paywalled, text origin |
| `data/people.csv` | 34 people/organisations: class, maths areas, COI, evidence URL, verified_by |
| `data/expected_voices.csv` | Who we expect to speak in each source (checks LLM recall, seeds gold sample) |
| `data/rejected.csv` | Rejected sources with reasons (incl. pre-event background) |
| `data/text/`, `data/manual_text/` | Clean source text (+ `index.csv` with sha256) / text pasted by hand |
| `data/TODO_data.md` | What still needs verifying |
| `config.yaml`, `ASSUMPTIONS.md` | Judgment calls and defaults |

## Method in brief
1. **Source register first.** Every source has a credibility tier (Primary, Expert, Reporting, Low). An author counts as a mathematician only if confirmed on a faculty page, zbMATH, ORCID, Google Scholar or the Mathematics Genealogy Project.
2. **Claimants are excluded from sentiment** (OpenAI, Anthropic, Alpöge) because of conflict of interest.
3. **LLM labelling** gives sentiment (−2 to +2), and areas tagged impacted / not impacted / contested, each with a supporting quote.
4. **Quote check:** a tag is dropped if its quote does not appear word for word in the source text. This is our hallucination control.
5. **Hand check:** 15 sources labelled by a team member without seeing LLM output. We report % agreement and Cohen's kappa.
6. **Weighting:** High = 1.0, Medium-High = 0.7, Medium = 0.5, Low = 0.3.

## Failed attempts
See [`FAILED_ATTEMPTS.md`](FAILED_ATTEMPTS.md). Updated throughout the day.

## Team contributions
- **Person A (Data lead):** _three sentences here_
- **Person B (Pipeline lead):** _three sentences here_
- **Person C (App and docs lead):** _three sentences here_

## AI assistance
We used Claude to search for and draft the initial source register, and to write `fetch.py` and the docs. Every source was opened and checked by a team member. Author classes were confirmed against faculty pages. Details are in `REPORT.md`.
