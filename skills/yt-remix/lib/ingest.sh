#!/usr/bin/env bash
# yt-remix Phase 1 · ingest
# Usage: ingest.sh <youtube-url> <slug>
# Creates $YT_REMIX_ROOT/<slug>/ (default ./yt-remix/<slug>/) with source/, audio/, scenes/, plan/, word_align/, fonts/, voiceover/, clips/, mascot/
# Downloads video + auto-captions, extracts audio, downloads Caveat font.
set -euo pipefail

URL="${1:?usage: ingest.sh <url> <slug>}"
SLUG="${2:?usage: ingest.sh <url> <slug>}"
DIR="${YT_REMIX_ROOT:-./yt-remix}/$SLUG"

mkdir -p "$DIR"/{source,audio,scenes,plan,plan/keyframes,word_align,fonts,voiceover,clips,mascot}

# Download video + try auto-captions
yt-dlp -f "bestvideo[height<=1080]+bestaudio/best[height<=1080]" \
  --merge-output-format mp4 \
  --write-auto-subs --sub-langs "en.*" --sub-format vtt --convert-subs srt \
  -o "$DIR/source/video.%(ext)s" "$URL"

# Extract audio for whisper fallback / analysis
ffmpeg -y -i "$DIR/source/video.mp4" -ar 16000 -ac 1 -vn "$DIR/audio/audio.wav"

# Pull metadata
yt-dlp --dump-single-json --no-download "$URL" > "$DIR/source/meta.json"

# Scene-detect + sample keyframes for style classification
ffmpeg -y -i "$DIR/source/video.mp4" \
  -vf "select='gt(scene,0.20)',scale=-2:480" -vsync vfr -q:v 3 \
  "$DIR/plan/keyframes/k_%03d.jpg" 2>/dev/null

# Cut-count + per-cut timestamps (for pacing analysis in Phase 2)
ffmpeg -i "$DIR/source/video.mp4" \
  -vf "select='gt(scene,0.20)',showinfo" -vsync vfr -f null - 2> "$DIR/source/scenes.log" || true
grep "pts_time" "$DIR/source/scenes.log" | sed -E 's/.*pts_time:([0-9.]+).*/\1/' > "$DIR/source/cuts.txt" || true

# Caveat font (cartoon-explainer recipe needs it; cheap to grab now even if not used)
if [ ! -f "$DIR/fonts/Caveat.ttf" ]; then
  curl -sL "https://github.com/google/fonts/raw/main/ofl/caveat/Caveat%5Bwght%5D.ttf" \
    -o "$DIR/fonts/Caveat.ttf"
fi

echo ""
echo "ingest complete → $DIR"
echo "  source:   $(ls -1 "$DIR/source" | tr '\n' ' ')"
echo "  audio:    $(ls -1 "$DIR/audio" | tr '\n' ' ')"
echo "  keyframes:$(ls -1 "$DIR/plan/keyframes" | wc -l) sampled"
echo "  cuts:     $(wc -l < "$DIR/source/cuts.txt" 2>/dev/null || echo 0) detected"
