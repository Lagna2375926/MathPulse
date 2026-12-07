# Assumptions (defaults; judges may change them in config.yaml / people.csv)

1. **Mathematician** = PhD in mathematics (Mathematics Genealogy Project) or ≥3 MSC-coded papers on zbMATH Open, and currently active in maths research or teaching. Must have an `evidence_url`; otherwise counted as `other`.
2. **Unit of analysis** = a *voice*: one person's view in one source. A news article quoting three mathematicians gives three voices.
3. **Primary sources** (OpenAI, the openai/math repo, Alpöge's note and thread, the Lean/Mathlib statement) are used for facts and excluded from sentiment.
4. **Conflict of interest**: employees of OpenAI or Anthropic are flagged (`coi`); results are reported with and without them.
5. **Sentiment target** = the development itself (the release or the claim), not AI in general.
6. **Date gate**: a source dated before its event is rejected (background items are listed in `rejected.csv`).
7. **Paywalled sources** are used through the public abstract and public quotes only (`text_origin = abstract_only`).
8. **Organisations** (AHM, Lean FRO) count as one voice each.
9. **Identifiable social accounts** (real name) are kept as Low-tier "loud" voices; pseudonymous posts are rejected.
10. **Events** are analysed jointly and separately (`event_tags`).
