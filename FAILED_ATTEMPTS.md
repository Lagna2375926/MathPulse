# Failed attempts log

Add one entry each time something doesn't work. Judges read this, so keep it honest and short.

| Time | Who | What we tried | What went wrong | What we did instead |
|---|---|---|---|---|
| 10:40 | Data | Use aggregator sites (aiweekly.co, officechai, tech-insider) as sources | Several are auto-generated; one mixed up two events and gave wrong numbers | Kept them only as pointers to originals; listed them in `excluded.csv` |
| 10:45 | Data | Trust headline that "Tao backs boycott" of OpenAI | Overstated: Tao reposted the AHM statement, did not call for a boycott himself | Excluded (X03); used the AHM statement itself as the source |
| 10:50 | Data | Open the two YouTube links from the brief through a web fetch tool | Tool could not load YouTube pages | Added transcript download to `fetch.py` (`--only S57 S58`) |
| 11:00 | Pipeline | Scrape X posts and Nature articles directly | X needs login; Nature is paywalled | `fetch.py` skips these and asks for manual paste into `data/manual/` |
| | | | | |
| 12:45 | Data | Keep 61 article-level rows | Design counts voices, not articles; many rows were the same article | Merged into 34 documents + 42 expected voices; moved person info to people.csv |
| 12:45 | Data | Keep pre-event items (Fields letter, Gowers, Anthropic Aug post) | Fail the date gate | Moved to rejected.csv as "background only" |
| 12:45 | Data | Keep forum threads (Physics Forums, Slashdot, HN) as "loud" voices | Posters are pseudonymous, design rejects anonymous | Rejected; loud voices = named X accounts + journalists |
