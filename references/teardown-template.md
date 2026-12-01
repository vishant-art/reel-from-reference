# Teardown template

Fill this in from `teardown.sh` output, the contact sheets and the reference transcript. Put a time and a sheet name next to every claim.

## 0. Header

- Reference: file, size, fps, duration
- Evidence: sheet files, transcript file, loudness file
- What could not be measured (for example: "audio claims come from loudness and transcript, not listening")

## 1. What our brief or draft got wrong

| Brief or draft says | What the reference actually does | Evidence (time, sheet) |
|---|---|---|

## 2. Cuts

- Detection threshold used, counts at 0.15 / 0.2 / 0.25 / 0.3 / 0.4
- Final checked count, number of shots, average shot length, cuts per minute
- Longest shots and why they are long (a camera move, a held card)

| # | In (s) | Length (s) | Shot | Source type (photo, film, interview, stock, graphic, AI) | Framing (wide, medium, close, extreme close) | Motion | Transition in |
|---|---|---|---|---|---|---|---|

## 3. Cut-to-speech sync

- Median gap from cut to nearest word start (`cut_sync.py`)
- Cuts within 0.12 s
- Which words cuts land on (nouns, numbers, names)

## 4. Transition inventory

| Type | Count | Where |
|---|---|---|
| Hard cut to a new source | | |
| Crop-cut or punch-in inside one image | | |
| Cut to a typographic card | | |
| Whip pan | | |
| Zoom blur | | |
| Defocus or dissolve | | |
| Flash to white | | |
| Continuous camera move replacing cuts | | |

## 5. Caption system

| Property | Measured |
|---|---|
| Typeface and weight | |
| Case and punctuation | |
| Colour, shadow, outline, box | |
| Default size (% of frame height) | |
| Emphasis size, and how often per minute | |
| Position (default, and when it moves) | |
| Grouping (one word, or more) | |
| In and out animation | |
| Typographic cards: style and count | |

## 6. Graphics and overlays

| Element | Time | How it is built and animated |
|---|---|---|

## 7. Sound

- Music: under everything or only some sections; style; level against the voice
- Voice: words per minute; gaps between sentences
- Sound effects: on transitions, on actions, or none
- Integrated loudness and true peak of the reference

## 8. Structure

- Hook (first 3 seconds): what is seen, what is said
- Sections and where they turn
- Ending: callback, call to action, brand card

## 9. Build checklist from this teardown

A numbered list of the techniques the build must use, each tied to a row above.
