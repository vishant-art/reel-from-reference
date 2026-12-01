#!/usr/bin/env python3
"""Turn word timings from a transcriber into one-word caption units and named anchors.

The script text is the source of spelling; the transcriber gives the times. Words are
matched with difflib, so a transcriber's odd spellings ("$1 .5 billion", "co -created")
do not break the alignment, and unmatched words get times interpolated from neighbours.

Usage:
  word_captions.py --words words.json --script script.txt --out timeline.json
                   [--groups groups.json] [--anchors anchors.json]

words.json  : a list of {"w": word, "s": start, "e": end}, or Whisper's JSON output
              (segments[].words[] with word/start/end) - both are accepted.
script.txt  : the voiceover exactly as written (the spelling you want on screen).
groups.json : optional, units shown as one caption, with an emphasis flag, e.g.
              [{"words": ["one", "and", "a", "half", "billion"], "show": "1.5 billion", "emph": true},
               {"words": ["Gold", "chains"], "show": "Gold chains"}]
anchors.json: optional, {"name": "phrase from the script"}; each phrase's first occurrence
              becomes a named start time the edit can pin shots to.

Output timeline.json: {"captions": [{"t", "s", "e", "emph"}], "anchors": {name: time}, "end": time}
Re-run after any new voiceover and the whole edit re-times.
"""
import argparse
import difflib
import json
import re
import sys

norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())


def load_words(path):
    data = json.load(open(path))
    if isinstance(data, dict) and "segments" in data:
        out = []
        for seg in data["segments"]:
            for w in seg.get("words", []):
                out.append({"w": w["word"].strip(), "s": float(w["start"]), "e": float(w["end"])})
        return out
    return [{"w": str(w["w"]).strip(), "s": float(w["s"]), "e": float(w["e"])} for w in data]


def stitch(words):
    """Join fragments a transcriber splits off: '-created', '.5'."""
    out = []
    for w in words:
        t = w["w"]
        if out and (t.startswith("-") or (t.startswith(".") and t[1:2].isdigit())):
            out[-1] = dict(out[-1], w=out[-1]["w"] + t, e=w["e"])
        elif t:
            out.append(dict(w))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--words", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--groups")
    ap.add_argument("--anchors")
    a = ap.parse_args()

    ws = stitch(load_words(a.words))
    tokens = open(a.script).read().split()
    if not tokens or not ws:
        sys.exit("empty script or word list")

    sm = difflib.SequenceMatcher(None, [norm(t) for t in tokens], [norm(w["w"]) for w in ws], autojunk=False)
    tm = [None] * len(tokens)
    matched = 0
    for b in sm.get_matching_blocks():
        for k in range(b.size):
            tm[b.a + k] = (ws[b.b + k]["s"], ws[b.b + k]["e"])
            matched += 1
    for i in range(len(tm)):  # interpolate unmatched tokens between neighbours
        if tm[i] is None:
            p = next((tm[j] for j in range(i - 1, -1, -1) if tm[j]), (0.0, 0.0))
            n = next((tm[j] for j in range(i + 1, len(tm)) if tm[j]), (p[1] + 0.3, p[1] + 0.3))
            tm[i] = (p[1], n[0])

    groups = json.load(open(a.groups)) if a.groups else []
    clean = lambda t: t.strip(".,!?;:\"'").lower()
    caps, i = [], 0
    while i < len(tokens):
        for g in groups:
            seq = g["words"]
            if [clean(t) for t in tokens[i:i + len(seq)]] == [clean(t) for t in seq]:
                caps.append(dict(t=g["show"], s=round(tm[i][0], 3), e=round(tm[i + len(seq) - 1][1], 3), emph=bool(g.get("emph"))))
                i += len(seq)
                break
        else:
            caps.append(dict(t=tokens[i].strip(".,;:\"'"), s=round(tm[i][0], 3), e=round(tm[i][1], 3), emph=False))
            i += 1

    anchors = {}
    if a.anchors:
        for name, phrase in json.load(open(a.anchors)).items():
            ph = [norm(x) for x in phrase.split()]
            hit = next((k for k in range(len(tokens)) if [norm(t) for t in tokens[k:k + len(ph)]] == ph), None)
            if hit is None:
                sys.exit(f"anchor phrase not found in script: {name}: {phrase!r}")
            anchors[name] = round(tm[hit][0], 3)

    end = round(tm[-1][1], 3)
    json.dump(dict(captions=caps, anchors=anchors, end=end), open(a.out, "w"), indent=1)
    emph = sum(c["emph"] for c in caps)
    print(f"{len(caps)} caption units ({emph} emphasis), {len(anchors)} anchors, end {end}s; "
          f"{matched}/{len(tokens)} script words matched to the transcript")
    if matched < 0.9 * len(tokens):
        print("warning: under 90% matched - is this the right voiceover for this script?", file=sys.stderr)


if __name__ == "__main__":
    main()
