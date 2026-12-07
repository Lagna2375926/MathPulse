# Source register: credibility and author-class rubric

## Scope
- In scope: public commentary on (a) OpenAI's release of 722 AI-generated manuscripts on 06-Oct-2026 (`event = OpenAI_722`) and (b) Levent Alpöge's Riemann Hypothesis claim with Claude on 20-Nov-2026 (`event = Alpoge_RH`). `both` = covers both events.
- `context_pre_window` = before 06-Oct-2026 (Fields medallists' letter, Gowers, Anthropic's August result). Use for background and R2 context only. **Not counted in R1 sentiment.**
- Out of scope: judging whether the manuscripts are correct, and anything behind a login.

## Author class
| Class | Rule |
|---|---|
| `mathematician` | Holds or is studying for a maths PhD, or is employed in a maths department or maths research role. Confirm on one of: faculty page, zbMATH Open, ORCID, Google Scholar, Mathematics Genealogy Project. Record which one in `verified_via`. |
| `other` | Journalists, AI researchers, engineers, forum users. |
| `organisation` | Labs (OpenAI, Anthropic), Lean FRO/Mathlib, AHM. AHM counts as a mathematicians' body but is weighted once. |
| `unverified` | Can't confirm yet. Not counted as a mathematician until checked. |

## Credibility tier
| Tier | Credibility | Weight | Examples |
|---|---|---|---|
| Primary | High | 1.0 | OpenAI announcement and repo, Alpöge's note, Lean FRO statement |
| Expert commentary | High | 1.0 | Named mathematicians quoted directly, their blogs and talks |
| Reporting | Medium-High / Medium | 0.7 / 0.5 | Nature, Quanta, SciAm, Smithsonian, NPR / The Register, IFLScience |
| Low | Low | 0.3 | Forums, anonymous posts, unverified social accounts |
| Excluded | - | 0 | See `excluded.csv` |

## Rules applied
1. **Claimants and conflicts of interest are excluded from sentiment counts:** OpenAI, Anthropic and Alpöge (S01–S05, S07, S15).
2. A quote reached through an aggregator is kept only if the original outlet is named. The `via` column records the route. Replace the URL with the original before the demo.
3. One person can appear several times (Tao, Bloom, Radziwiłł, Sutherland). For R1, use one row per person per event, keeping their latest statement.
4. `stance_hint` and `activities_hint` are preliminary labels from the team's reading. The LLM labels and the hand-check replace them.
5. Notes marked `CHECK` or `TBD` must be resolved before the final run.

## Known discrepancies (mention in REPORT.md)
- Manuscript count: 722 at release, 719 after 3 withdrawals, 721 per the repo on 27 Oct. Quanta says 377 results; others say 372 families.
- Lean coverage: Nature summary says 162 of 722 had main results in Lean. hyper.ai says 42%. Use Nature's figure.
- S33 attribution to Maynard confirmed on the SMC page.
