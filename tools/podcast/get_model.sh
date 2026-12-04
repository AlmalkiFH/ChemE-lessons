#!/usr/bin/env bash
# Fetch the Kokoro-82M voice model (int8 ONNX) and the two voices used by the podcast,
# from npm (the only model source reachable from the scheduled task's sandbox).
# Every file is pinned by SHA-256; the script refuses to continue on any mismatch.
set -euo pipefail
CACHE="${EJ_TTS_CACHE:-$HOME/.cache/ej-tts}"
MODEL_SHA=fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478
declare -A VOICE_SHA=(
  [af_heart]=d583ccff3cdca2f7fae535cb998ac07e9fcb90f09737b9a41fa2734ec44a8f0b
  [am_michael]=1d1f21dd8da39c30705cd4c75d039d265e9bc4a2a93ed09bc9e1b1225eb95ba1
)
mkdir -p "$CACHE"
check() { echo "$2  $1" | sha256sum -c --quiet - || { echo "SHA-256 mismatch: $1" >&2; exit 1; }; }

if [ ! -f "$CACHE/kokoro-q8.onnx" ]; then
  d=$(mktemp -d); (cd "$d" && npm pack kokoro-q8-shards@1.0.0 --silent >/dev/null && tar -xzf kokoro-q8-shards-1.0.0.tgz)
  cat "$d"/package/kokoro-q8.part{0..5}.bin > "$CACHE/kokoro-q8.onnx.tmp"
  check "$CACHE/kokoro-q8.onnx.tmp" "$MODEL_SHA"; mv "$CACHE/kokoro-q8.onnx.tmp" "$CACHE/kokoro-q8.onnx"; rm -rf "$d"
fi
check "$CACHE/kokoro-q8.onnx" "$MODEL_SHA"

if [ ! -f "$CACHE/voices.npz" ]; then
  d=$(mktemp -d); (cd "$d" && npm pack kokoro-local-runtime@0.1.0 --silent >/dev/null && tar -xzf kokoro-local-runtime-0.1.0.tgz)
  for v in "${!VOICE_SHA[@]}"; do check "$d/package/voices/$v.bin" "${VOICE_SHA[$v]}"; cp "$d/package/voices/$v.bin" "$CACHE/"; done
  python3 -I - "$CACHE" <<'PY'
import sys, numpy as np, os
c = sys.argv[1]
np.savez(os.path.join(c, "voices.npz"), **{v: np.fromfile(os.path.join(c, v + ".bin"), dtype=np.float32).reshape(-1, 1, 256)
                                            for v in ("af_heart", "am_michael")})
PY
  rm -rf "$d"
fi
python3 -c "import kokoro_onnx, soundfile" 2>/dev/null || pip install -q --break-system-packages kokoro-onnx soundfile
echo "MODEL=$CACHE/kokoro-q8.onnx"
echo "VOICES=$CACHE/voices.npz"
