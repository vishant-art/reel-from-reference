#!/usr/bin/env python3
"""Measure how tightly cuts land on spoken words, for a reference reel or your own draft.

Usage: cut_sync.py --cuts cuts.txt --words words.json [--window 0.12]

cuts.txt  : one cut time per line in seconds (teardown.sh writes this).
words.json: [{"w","s","e"}] or Whisper JSON (segments[].words[]).

Prints the median gap between each cut and the nearest word start, how many cuts fall
within the window, and the word each cut lands on. Compare the reference's numbers with
your draft's: if the reference cuts on the noun and yours cut between words, fix it.
"""
import argparse
import json
import statistics


def load_words(path):
    d = json.load(open(path))
    if isinstance(d, dict) and "segments" in d:
        return [(w["word"].strip(), float(w["start"])) for s in d["segments"] for w in s.get("words", [])]
    return [(str(w["w"]).strip(), float(w["s"])) for w in d]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cuts", required=True)
    ap.add_argument("--words", required=True)
    ap.add_argument("--window", type=float, default=0.12)
    a = ap.parse_args()

    cuts = [float(x) for x in open(a.cuts).read().split()]
    words = load_words(a.words)
    if not cuts or not words:
        raise SystemExit("no cuts or no words")
    rows = []
    for c in cuts:
        w, s = min(words, key=lambda ws: abs(ws[1] - c))
        rows.append((c, s - c, w))
    gaps = [abs(g) for _, g, _ in rows]
    near = sum(g <= a.window for g in gaps)
    print(f"cuts: {len(cuts)}   median gap to nearest word start: {statistics.median(gaps):.3f} s   "
          f"within {a.window:.2f} s: {near}/{len(cuts)}")
    for c, g, w in rows:
        print(f"{c:8.2f}  {g:+.3f}  {w}")


if __name__ == "__main__":
    main()
