---
name: reel-from-reference
description: Rebuild a reference reel's edit style for your own topic. Frame-level teardown of the reference first (cuts, captions, transitions, sound), then a fact-checked script, voiceover, word-timed captions, footage from free licensed sources with a credits file, a code-built edit (Remotion or similar) anchored to spoken words, and mastering. Use for "make a reel like this one", "copy this editing style", "recreate this reel for our topic", "faceless explainer reel".
---

# Reel from reference

Someone sends a reel and says "make ours like this". This skill turns that into a measured spec, then builds a new reel on your topic that matches the reference's editing, without copying its footage.

## When to use

- A storytelling or explainer reel (voiceover over footage, photos and type) whose style you want to match.
- A faceless brand or founder reel built from stock, archive and graphics.
- You built a first version and it "does not feel like the reference". Do the teardown now.

For a person talking to camera, use [`talking-head-ad-edit`](https://github.com/vishant-art/talking-head-ad-edit) instead. For an animated story ad, use [`ai-story-ad-studio`](https://github.com/vishant-art/ai-story-ad-studio).

## Inputs you need

- The reference video file (download it with yt-dlp if it is public and you are allowed to).
- The topic, the one point the reel makes, and the call to action.
- The output shape: **confirm 9:16 (Reels, Shorts) or 16:9 (YouTube) before anything else.** Rebuilding for the other shape later means re-framing every shot.
- Tools: ffmpeg 4.4+ (with ffprobe, which ships with it), Python 3, a transcriber with word timestamps (Whisper or similar), a text-to-speech model or a human voice, and a code-based editor (Remotion is what we used) or a timeline editor.

## The order matters

1. Teardown of the reference
2. Script and fact check
3. Voiceover
4. Word timings and caption units
5. Footage with licences recorded
6. Build anchored to spoken words
7. Sound and master
8. Compare against the reference

Why the teardown comes first: our first build from a written style brief scored about 30% of the reference by the requester's judgement. The brief said things like "white flash between sections" and "two-tier captions". Measured frame by frame, the reference had no white flashes at all, and its captions were one small word at a time with big words only four times in 94 seconds. The second build, made from the measured teardown, was accepted. Watching a reel and describing it gets the details wrong; measuring it does not.

## Step 1. Teardown

```bash
scripts/teardown.sh reference.mp4 teardown/ 0.25 4
```

It writes a cut list, shot lengths, a summary (cut count, average shot length, cuts per minute, counts at other thresholds, longest shots), 4 fps contact sheets and a loudness envelope. Then:

1. **Check every detected cut against the sheets.** Push-ins, flashes and fast motion inside one shot can score as cuts; crop-cuts inside one photo can score low. Look where the count jumps between thresholds.
2. **Transcribe the reference with word times** and run `scripts/cut_sync.py --cuts teardown/cuts.txt --words ref_words.json`. It reports how close cuts land to word starts. Good storytelling reels cut on the noun being said ("gold", "fraud"), often with a median gap under 0.1 s.
3. **Fill in the teardown template** in `references/teardown-template.md`: cut table, transition inventory, caption system (typeface, case, colour, size tiers as % of frame height, position, grouping, in/out animation, how often big words appear), graphics, sound (music under everything or not, loudness, SFX on transitions or not), pacing (words per minute), structure (hook, sections, callback ending).
4. **Write a "what we got wrong" table** if you have an earlier draft or a written brief: what it says, what the reel actually does, the evidence (sheet and time).

Be honest about what you could not measure. If you cannot listen, say audio claims come from loudness and transcript data.

## Step 2. Script and fact check

- Write the voiceover as one person talking: full sentences that lead into each other. Match the reference's structure (hook, setup, turn, payoff, callback, call to action), not its words.
- Match its pace. Count the reference's words per minute from the transcript (one storytelling reel we measured ran at about 180) and write to that length.
- **Verify every fact** against a primary source and keep a fact-notes list with links. Story reels about real people and companies are full of repeated myths. In our build, one well-known claim about who appeared in a famous group photo turned out to be false.
- Run the script through [`plain-english-copy-gate`](https://github.com/vishant-art/plain-english-copy-gate).

## Step 3. Voiceover

- A human voice is best. If you use text-to-speech, test two or three voices on the first two sentences before generating the whole script.
- Generate per sentence with fixed gaps, so you can re-do one line without re-timing everything.
- Hard words (acronyms, names) often come out wrong. Many TTS models accept inline phonemes; spell the sound out and re-generate just that sentence.
- On a laptop with 8 GB of memory, small open models (Kokoro, Apache-2.0) ran fine; larger voice-cloning models made the machine swap. Run one heavy job at a time.

## Step 4. Word timings and caption units

Transcribe your voiceover with word timestamps, then:

```bash
scripts/word_captions.py --words vo_words.json --script script.txt \
  --groups groups.json --anchors anchors.json --out timeline.json
```

- The script text gives the spelling; the transcript gives the times. Words are aligned with difflib, so transcription quirks do not break it.
- `groups.json` lists units shown as one caption (names, numbers, compound nouns) and the few emphasis moments.
- `anchors.json` names the phrases each shot starts on. Every shot in the edit is pinned to an anchor, so a new voiceover re-times the whole reel by re-running this one command.

Caption rules that came out of the teardown:
- **One small word per caption** by default, replaced at each word's start. Group only names, numbers and compound nouns.
- **Big emphasis words are rare**, around one every 20 seconds. Scarcity is what makes them land.
- **Captions sit in the negative space** of each shot, not always centred, and never over a face.
- **Hard on, hard off.** No pop or bounce animation on ordinary words.

## Step 5. Footage, with licences recorded

Sources that worked without API keys or paid accounts:

| Source | What it has | Licence to record |
|---|---|---|
| Mixkit | Stock video clips (city, tech, money, people) | Mixkit free licence; note each clip id |
| Wikimedia Commons | Public-domain government video (space, science), photos of public figures | Per file: CC BY, CC BY-SA or public domain; note author and licence |
| Internet Archive, Prelinger collection | Mid-century archive film | Mostly public domain; check each item's licence field |

Write a `CREDITS.txt` as you go: file, source, author, licence, and what the licence requires (CC BY needs an attribution line in the caption or description). Some stock sites block scripted downloads; do not work around that.

Do not reuse copyrighted film or TV clips from the reference. The reference's style is what you copy; its footage belongs to someone else. Where the reference uses a famous film scene, use a licensed clip, a photo crop-cut, or a designed card that makes the same point.

## Step 6. Build anchored to spoken words

In Remotion (or any code-based editor), read `timeline.json` and pin every shot's start to an anchor, so cuts land on the word.

Techniques the reference used that a plain cut list misses (check your own teardown):
- **Crop-cuts inside one photo.** Several punch-ins on details of one image, each with a slow push, cut on the noun.
- **White typographic cards** between sections, with words typed on in black, instead of white flashes.
- **Callback ending.** The opening image returns at the end.
- **Full frame.** No letterbox bars around 16:9 footage in a 9:16 reel; crop and reframe.

Visual rules:
- No white flashes unless your teardown found them.
- No crossfades between ordinary shots; hard cuts.
- Text never touches the frame edge.

## Step 7. Sound and master

- A music bed under everything, ducked under the voice. Licensed music only.
- Real recorded sound effects, if the reference uses them. Synthesised tones (sine sweeps, generated whooshes) read as a template.
- Master to about -14 LUFS integrated, true peak under -1 dBTP. [`talking-head-ad-edit`](https://github.com/vishant-art/talking-head-ad-edit) has a mix and master script.

## Step 8. Compare against the reference

Run `teardown.sh` on your draft and put the two summaries side by side: cuts per minute, average shot length, longest shot, cut-to-word median gap, caption size and position, loudness. Then compare contact sheets at the same times. List every difference and fix or justify it before showing anyone.

## Common traps

- Building from a written style brief or memory of the reference instead of a measured teardown.
- Centred bold captions on every shot plus synthesised sound effects. This combination is what people call "AI-looking".
- Captions with three or four words at a time when the reference shows one.
- Facts copied from other reels without a source.
- A voiceover change after the edit is built, with shots timed by hand. Anchor to words so a new voiceover re-times automatically.
- Starting heavy renders in parallel on a small machine. Run one at a time and lower render concurrency.
- Forgetting the credits file until the end, then not knowing where a clip came from.

## Worked example

All numbers are examples.

Reference: a 94-second 16:9 storytelling reel about a startup's early fraud problem. Requested output: 9:16.

Teardown: 60 edit points after checking (57 detected at 0.25, 52 at 0.3; the difference was crop-cuts in one photo), average shot 1.5 s, about 38 cuts a minute, one 10-second continuous camera move. Captions: one small word at about 4.6% of frame height, at 70% down the frame, hard on and off; four big words in the whole reel. Six white typographic cards, no white flashes. Cut-to-word median gap 0.085 s.

What the earlier brief got wrong: it said "white flash between sections" (there were none) and "two-tier captions on every line" (the default was one small word).

Build: 66-second script at about 180 words a minute, 11 facts checked, one removed. Voiceover generated per sentence; two names fixed with inline phonemes. 15 Mixkit clips and 8 Wikimedia Commons photos, all in CREDITS.txt. 45 anchors from `word_captions.py`; every shot pinned to one.

Compare: draft cut-to-word median 0.08 s; 37 cuts in 66 s against the reference's rate of 38 a minute, so 5 crop-cuts were added. Mastered at -14.1 LUFS, true peak -1.4 dBTP.

## What good output looks like

- `teardown.md` with measured numbers and the evidence for each claim.
- A script with a fact-notes list and sources.
- `timeline.json` with caption units and anchors.
- `CREDITS.txt` covering every clip, photo, music and sound effect.
- The final video in the confirmed shape, with a side-by-side comparison table against the reference.
