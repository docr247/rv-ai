#!/usr/bin/env bash
# One-time setup for a fresh machine: Python packages + the free Kokoro voice model.
set -e
cd "$(dirname "$0")"
pip install -q --break-system-packages -r requirements.txt 2>/dev/null || pip install -q -r requirements.txt
mkdir -p .cache/kokoro
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s ".cache/kokoro/$f" ] || curl -sSL -o ".cache/kokoro/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
which ffmpeg >/dev/null || echo "WARNING: ffmpeg not found"
echo "studio ready"
