"""Run the two rewrite prompts on the 100-sentence sample with a local Llama (Ollama).

Usage:
    python3 scripts/rewrite_llama.py                     # all 100 rows, llama3:latest
    python3 scripts/rewrite_llama.py --limit 5           # quick test
    python3 scripts/rewrite_llama.py --model llama3.2:3b

Writes data/llama_rewrites_sample100.csv with the columns
id, sentence, Rewritten - P1: plain, Rewritten - P2: condition aware.
Needs the Ollama app running. Decoding is greedy (temperature 0, fixed seed),
so reruns give the same output.
"""
import argparse, csv, json, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "condition_pairs_sample100.csv"
OUT = ROOT / "data" / "llama_rewrites_sample100.csv"
OLLAMA = "http://localhost:11434/api/chat"

# Keep these identical to the wording used with ChatGPT so the comparison is fair.
P1 = ("Rewrite the following privacy policy sentence in plain English that an average "
      "reader can understand. Reply with only the rewritten sentence."
      "\n\n{sentence}")
P2 = ("Rewrite the following privacy policy sentence in plain plain English that an average "
      "reader can understand. Keep every condition (for example \u201cif\u201d, \u201cunless\u201d, "
      "\u201conly when\u201d) so that the meaning does not change. "
      "Reply with only the rewritten sentence."
      "\n\n{sentence}")

COL_P1 = "Rewritten - P1: plain"
COL_P2 = "Rewritten - P2: condition aware"

def ask(model, prompt):
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"temperature": 0, "seed": 42},
    }).encode()
    req = urllib.request.Request(OLLAMA, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        text = json.load(r)["message"]["content"].strip()
    # Llama often opens with "Here is the rewritten sentence:"; drop that line.
    lines = text.split("\n")
    if len(lines) > 1 and lines[0].lower().startswith("here") and lines[0].rstrip().endswith(":"):
        text = "\n".join(lines[1:]).strip()
    return text.strip('"').strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama3:latest")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()

    rows = list(csv.DictReader(open(IN, encoding="utf-8-sig")))[: a.limit]
    cols = ["id", "sentence", COL_P1, COL_P2]

    with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for i, r in enumerate(rows, 1):
            s = r["sentence"]
            out = {"id": r["id"], "sentence": s,
                   COL_P1: ask(a.model, P1.format(sentence=s)),
                   COL_P2: ask(a.model, P2.format(sentence=s))}
            w.writerow(out)
            f.flush()
            print(f"{i}/{len(rows)} {r['id']}", file=sys.stderr)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
