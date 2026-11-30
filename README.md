# Do plain-English rewrites of privacy policies drop conditions?

Privacy policies say things like "we share your data **only if** you consent". When those sentences are rewritten in plain English, the condition sometimes disappears or changes meaning. We measure how often that happens, first in human rewrites and then in LLM rewrites.

Data: [APPSI-139](https://github.com/EnlightenedAI/APPSI-139) (139 app privacy
policies with expert plain-English rewrites, CC BY 4.0).

## How to run

Put APPSI-139's `annotation.json` and `rewrite.json` in `data/raw/` (git-ignored), then from the repo root:

```bash
python scripts/00_combine.py   # joins them by sentence text -> data/raw/appsi139_combined.json
python scripts/filter.py       # picks the 100 condition sentences -> data/condition_pairs_sample100.csv
```
