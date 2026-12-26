#!/usr/bin/env bash
# CoderAnimeMe — inspect recordings, then build the final video (needs ffmpeg).
# Usage:  ./inspect-and-build.sh <folder-with-clips> [voiceover.mp3]
#   clips expected in folder: 01-output.mp4  02-typing.mp4
# Output: <folder>/03_exports/final-1080p-9x16.mp4  (+ frame-*.jpg stills)
# Refuses to run without ffmpeg — Arena must never fake a render.
set -euo pipefail
DIR="${1:?usage: inspect-and-build.sh <clips-folder> [voiceover.mp3]}"
VOICE="${2:-}"

command -v ffmpeg  >/dev/null || { echo "ERROR: ffmpeg not found. Install it first (https://ffmpeg.org/download.html)"; exit 1; }
command -v ffprobe >/dev/null || { echo "ERROR: ffprobe not found (ships with ffmpeg)."; exit 1; }

echo "== Inspect =="
for f in "$DIR"/*.mp4; do
  echo "--- $f"
  ffprobe -v error -show_entries format=duration,size \
    -show_entries stream=codec_type,width,height,r_frame_rate -of default=noprint_wrappers=1 "$f"
done

mkdir -p "$DIR/03_exports"
OUT="$DIR/03_exports/final-1080p-9x16.mp4"
AUDIO_ARGS=(); AUDIO_MAP=()
if [ -n "$VOICE" ]; then
  AUDIO_ARGS=(-i "$VOICE"); AUDIO_MAP=(-map 2:a)   # inputs: 0=output 1=typing 2=voice
  echo "Voiceover detected: $VOICE"
fi

# Hook 3s (result) + typing (full) + payoff 4s (result tail on a loop) -> 1080x1920, -14 LUFS
ffmpeg -y -i "$DIR/01-output.mp4" -i "$DIR/02-typing.mp4" ${AUDIO_ARGS[@]+"${AUDIO_ARGS[@]}"} \
  -filter_complex "[0:v]trim=end=3,setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];\
[0:v]trim=start=8:end=12,setpts=PTS-STARTPTS[v2];\
[v0][v1][v2]concat=n=3:v=1:a=0,scale=1080:1920:force_original_aspect_ratio=decrease,\
pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v]" \
  -map "[v]" ${AUDIO_MAP[@]+"${AUDIO_MAP[@]}"} \
  -c:v libx264 -pix_fmt yuv420p -preset medium -crf 18 \
  ${VOICE:+-c:a aac -b:a 160k -af loudnorm=I=-14:TP=-1:LRA=11} \
  -shortest "$OUT"

echo "== Frames for thumbnail choice =="
ffmpeg -y -i "$OUT" -vf "fps=1/2" "$DIR/03_exports/frame-%02d.jpg" 2>/dev/null || true
echo "DONE -> $OUT"
ls -lh "$DIR/03_exports/"
