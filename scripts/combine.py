"""combine annotation.json and rewrite.json into one file

The two files use different ids, so pairs are matched by sentence text. Rewrites with no matching annotation
are skipped.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
FLAGS = ["Important", "Risk", "Sensitive"]


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


# sentence text -> labels (repeated boilerplate: the last occurrence wins)
labels = {}
for a in read_jsonl(RAW / "annotation.json"):
    labels[a["text"].strip()] = a["label"]

combined, missing = [], 0
for r in read_jsonl(RAW / "rewrite.json"):
    lab = labels.get(r["sentence"].strip())
    if lab is None:
        missing += 1
        continue
    combined.append({
        "id": r["id"],
        "original_sentence": r["sentence"],
        "simple_rewrite": r["rewrite"],
        "topics": [x for x in lab if x not in FLAGS],
        "important": "Important" in lab,
        "risk": "Risk" in lab,
        "sensitive": "Sensitive" in lab,
    })

with open(RAW / "appsi139_combined.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=1)
print(f"{len(combined)} pairs written to data/raw/appsi139_combined.json "
      f"({missing} rewrites had no matching annotation)")
