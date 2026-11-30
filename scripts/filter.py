"""find sentences with conditions and have a real human rewrite from rewrite.json
then sample 100 for labelling
"""
import csv, json, random, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "appsi139_combined.json"
OUT = ROOT / "data"

CONDITIONS = ["if", "unless", "except", "only if", "only when", "provided that",
              "subject to", "to the extent", "as long as", "in the event",
              "without your consent", "with your consent"]
pattern = re.compile(r"\b(" + "|".join(re.escape(c) for c in CONDITIONS) + r")\b", re.I)

data = json.load(open(RAW, encoding="utf-8"))
rows, seen = [], set()
for r in data:
    src, rw = r["original_sentence"].strip(), r["simple_rewrite"].strip()
    if src == rw or src in seen:          # skip copies and duplicate boilerplate
        continue
    found = sorted({m.lower() for m in pattern.findall(src)})
    if found:
        seen.add(src)
        rows.append({"id": r["id"], "sentence": src, "human_rewrite": rw,
                     "conditions": "; ".join(found)})

print(len(rows), "candidate pairs")
random.seed(42)
sample = random.sample(rows, 100)


def save(rows_, name):
    with open(OUT / f"{name}.jsonl", "w", encoding="utf-8") as f:
        for r_ in rows_:
            f.write(json.dumps(r_, ensure_ascii=False) + "\n")
    with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["id", "sentence", "conditions", "human_rewrite"])
        w.writeheader()
        w.writerows(rows_)


save(rows, "condition_pairs_all")
save(sample, "condition_pairs_sample100")
print("wrote data/condition_pairs_all + data/condition_pairs_sample100 (.csv and .jsonl)")
