#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <RAW_VIDEO_PATH> <PROJECT_DIR> [WHISPER_MODEL=small]"
  exit 1
fi

VIDEO_PATH="$1"
PROJECT_DIR="$2"
WHISPER_MODEL="${3:-small}"

if [[ ! -f "$VIDEO_PATH" ]]; then
  echo "[ERROR] Video file not found: $VIDEO_PATH"
  exit 1
fi

mkdir -p "$PROJECT_DIR/assets/sfx" "$PROJECT_DIR/assets/fonts" "$PROJECT_DIR/compositions" "$PROJECT_DIR/artifacts"

echo "[1/4] Copying source video into $PROJECT_DIR/assets/input-video.mp4 ..."
cp "$VIDEO_PATH" "$PROJECT_DIR/assets/input-video.mp4"

echo "[2/4] Probing metadata via ffprobe ..."
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate \
  -show_entries format=duration -of json \
  "$PROJECT_DIR/assets/input-video.mp4" > "$PROJECT_DIR/artifacts/metadata.json"

echo "[3/4] Extracting audio.mp3 via ffmpeg ..."
ffmpeg -y -i "$PROJECT_DIR/assets/input-video.mp4" -vn -acodec libmp3lame -q:a 2 "$PROJECT_DIR/artifacts/audio.mp3" >/dev/null 2>&1

echo "[4/4] Creating SFX manifest template ..."
cat << 'EOF' > "$PROJECT_DIR/artifacts/sfx_manifest.json"
{
  "schemaVersion": 1,
  "rule": "Every graphic card, PiP shrink/return, and punch-in MUST bind at least one SFX with peak-aligned startSec.",
  "bindings": []
}
EOF

echo "[DONE] Project initialized at: $PROJECT_DIR"
echo "Next step: Run local Whisper transcription:"
echo "  node ~/.agents/skills/hyperframes/scripts/plugin-cli.mjs transcribe \"$PROJECT_DIR/artifacts/audio.mp3\" -d \"$PROJECT_DIR/artifacts\" --json --model $WHISPER_MODEL"
