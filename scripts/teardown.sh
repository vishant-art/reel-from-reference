#!/usr/bin/env bash
# Frame-level teardown of a reference reel: cut list, shot-length stats,
# contact sheets, and a loudness envelope. Needs ffmpeg/ffprobe 4.4+ and awk.
set -euo pipefail

usage() {
  cat <<'EOF'
teardown.sh <reference.mp4> <out_dir> [threshold] [sheet_fps]

  threshold   scene-change score to count as a cut (default 0.25; try 0.2-0.4)
  sheet_fps   frames per second on the contact sheets (default 4)

Writes to out_dir:
  scene_scores.tsv   time and scene score for every frame (320 px analysis)
  cuts.txt           one cut time per line (seconds), score >= threshold
  shots.tsv          shot number, start, length
  summary.txt        duration, fps, size, cut count, average shot length, cuts per minute,
                     counts at other thresholds, longest shots
  sheet_NN.jpg       contact sheets, 4x4 tiles at sheet_fps (16 frames each, read left to right);
                     timestamps burned in when your ffmpeg has drawtext
  loudness.tsv       momentary loudness (LUFS) every 0.1 s
  loudness_summary.txt  integrated loudness and true peak of the reference

Every detected cut still needs checking against the sheets: push-ins, flashes and
fast motion inside one shot can score as cuts, and crop-cuts inside one photo can score low.
EOF
}

[[ "${1:-}" == "--help" || "${1:-}" == "-h" || $# -lt 2 ]] && { usage; exit 0; }
IN="$1"; OUT="$2"; TH="${3:-0.25}"; SFPS="${4:-4}"
[[ -f "$IN" ]] || { echo "No such file: $IN" >&2; exit 1; }
mkdir -p "$OUT"

DUR=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$IN")
IFS=, read -r W H RATE < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$IN")
FPS=$(awk -v r="$RATE" 'BEGIN{split(r,a,"/"); printf "%.3f", (a[2]?a[1]/a[2]:a[1])}')

# 1. Scene score for every frame.
ffmpeg -hide_banner -nostats -loglevel error -i "$IN" \
  -vf "scale=320:-2,select='gte(scene,0)',metadata=print:file=-" -an -f null - \
| awk '/pts_time/{for(i=1;i<=NF;i++) if($i ~ /^pts_time:/){split($i,a,":"); t=a[2]}}
       /lavfi.scene_score/{split($0,b,"="); printf "%.3f\t%.4f\n", t, b[2]}' > "$OUT/scene_scores.tsv"

awk -v th="$TH" '$2>=th && $1>0.05 {print $1}' "$OUT/scene_scores.tsv" > "$OUT/cuts.txt"

# 2. Shots and stats.
awk -v d="$DUR" 'BEGIN{s=0;n=0} {n++; printf "%d\t%.3f\t%.3f\n", n, s, $1-s; s=$1} END{n++; printf "%d\t%.3f\t%.3f\n", n, s, d-s}' \
  "$OUT/cuts.txt" > "$OUT/shots.tsv"

{
  echo "file: $(basename "$IN")"
  printf "duration: %.2f s   fps: %s   size: %sx%s\n" "$DUR" "$FPS" "$W" "$H"
  CUTS=$(wc -l < "$OUT/cuts.txt" | tr -d ' ')
  SHOTS=$((CUTS + 1))
  awk -v c="$CUTS" -v s="$SHOTS" -v d="$DUR" -v th="$TH" 'BEGIN{
    printf "threshold %.2f: %d cuts, %d shots, average shot %.2f s, %.1f cuts per minute\n", th, c, s, d/s, c/(d/60)}'
  echo "cut counts at other thresholds (check where the count jumps):"
  for t in 0.15 0.2 0.25 0.3 0.4; do
    printf "  %s: %s\n" "$t" "$(awk -v th="$t" '$2>=th && $1>0.05' "$OUT/scene_scores.tsv" | wc -l | tr -d ' ')"
  done
  echo "longest shots (start, length):"
  sort -t$'\t' -k3 -nr "$OUT/shots.tsv" | head -5 | awk -F'\t' '{printf "  %.2f s, %.2f s\n", $2, $3}'
} > "$OUT/summary.txt"

# 3. Contact sheets with timestamps.
TW=$(( W > H ? 480 : 270 ))
ffmpeg -hide_banner -loglevel error -y -i "$IN" -vf \
  "fps=$SFPS,scale=$TW:-2,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,tile=4x4:padding=4:margin=4" \
  -q:v 3 "$OUT/sheet_%02d.jpg" 2>/dev/null || {
echo "note: ffmpeg has no drawtext, sheets have no timestamps (tile n of sheet k = (k-1)*16+n-1 frames / sheet_fps)" >&2
ffmpeg -hide_banner -loglevel error -y -i "$IN" -vf "fps=$SFPS,scale=$TW:-2,tile=4x4:padding=4:margin=4" -q:v 3 "$OUT/sheet_%02d.jpg"; }

# 4. Loudness envelope and summary (only if there is an audio stream).
if ffprobe -v error -select_streams a:0 -show_entries stream=index -of csv=p=0 "$IN" | grep -q .; then
  ffmpeg -hide_banner -nostats -loglevel error -i "$IN" -vn \
    -af "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M:file=-" -f null - \
  | awk '/pts_time/{for(i=1;i<=NF;i++) if($i ~ /^pts_time:/){split($i,a,":"); t=a[2]}}
         /lavfi.r128.M/{split($0,b,"="); printf "%.2f\t%s\n", t, b[2]}' > "$OUT/loudness.tsv"
  ffmpeg -hide_banner -nostats -i "$IN" -vn -af ebur128=peak=true -f null - 2>&1 \
  | awk '/Integrated loudness:/{f=1} f && /I:|Peak:/{print}' | tr -s ' ' > "$OUT/loudness_summary.txt"
fi

cat "$OUT/summary.txt"
echo "sheets: $(ls "$OUT"/sheet_*.jpg | wc -l | tr -d ' ')   out: $OUT"
