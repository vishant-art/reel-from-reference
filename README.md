# reel-from-reference

Measures a reference reel frame by frame, then builds a new reel on your topic in the same edit style.

A Claude Code skill. It is part of [cosmisk-skills](https://github.com/vishant-art/cosmisk-skills), a set of skills for running Meta ads for D2C brands. The lessons come from Smashed, our performance marketing agency. Published by [Cosmisk](https://cosmisk.com).

## Install

```bash
git clone https://github.com/vishant-art/reel-from-reference ~/.claude/skills/reel-from-reference
```

Start a new Claude Code session and the skill loads. To use it in one project only, clone it into that project's `.claude/skills/` folder.

## Needs

- ffmpeg 4.4 or newer, with ffprobe (`brew install ffmpeg` on macOS, `sudo apt install ffmpeg` on Ubuntu). Contact sheets get timestamps only if your ffmpeg has the drawtext filter; without it the script says so and still makes the sheets.
- Python 3 (standard library only) for `word_captions.py` and `cut_sync.py`.
- A transcriber with word timestamps for steps 1 and 4, for example Whisper (`pip install openai-whisper`). Not needed for the first run.
- For the build: a voice (human or text-to-speech) and a code-based editor such as Remotion, or any timeline editor.

## First run

Make a 6-second test clip with two cuts, then tear it down:

```bash
ffmpeg -y -f lavfi -i testsrc=size=640x360:rate=25:duration=2 -f lavfi -i smptebars=size=640x360:rate=25:duration=2 -f lavfi -i color=c=red:size=640x360:rate=25:duration=2 -filter_complex "[0][1][2]concat=n=3:v=1:a=0" test_reel.mp4
bash ~/.claude/skills/reel-from-reference/scripts/teardown.sh test_reel.mp4 teardown
```

You should see "threshold 0.25: 2 cuts, 3 shots, average shot 2.00 s", the cut counts at other thresholds, and the longest shots. The `teardown` folder holds `cuts.txt`, `shots.tsv`, `summary.txt` and two contact sheets. Then run the same command on the reel you want to match, or tell Claude "make a reel like this one" and give it the file.

## Inside

- `SKILL.md`: the method and the rules, with the reason for each.
- `scripts/`: helper scripts. Run any of them with `--help` first.
- `references/`: longer reference material the skill reads when needed.

## Use with care

Read the rules in SKILL.md and check what Claude produces before you use it. Example numbers are labelled as examples. Nothing here promises a result.

## Licence

MIT. See [LICENSE](LICENSE).
