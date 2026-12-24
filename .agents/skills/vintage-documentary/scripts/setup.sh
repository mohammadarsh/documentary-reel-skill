#!/usr/bin/env bash
# One-time setup: Python packages (+ an ffmpeg binary if the system has none). Safe to re-run.
set -e
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
PIPX=""; pip3 install --help 2>/dev/null | grep -q break-system-packages && PIPX="--break-system-packages"
need=""
python3 -c "import numpy, scipy, PIL" 2>/dev/null || need="$need numpy scipy pillow"
python3 -c "import faster_whisper" 2>/dev/null || need="$need faster-whisper"
which ffmpeg >/dev/null 2>&1 || python3 -c "import imageio_ffmpeg" 2>/dev/null || need="$need imageio-ffmpeg"
if [ -n "$need" ]; then pip3 install -q $need $PIPX || pip3 install -q --user $need; fi
python3 - <<EOF
from PIL import ImageFont
d = "$SKILL/assets/fonts/"
for f, w in [("Cinzel.ttf", 700), ("Montserrat.ttf", 900), ("Quicksand.ttf", 600)]:
    ImageFont.truetype(d + f, 20).set_variation_by_axes([w])
for f in ("SpecialElite.ttf", "PinyonScript.ttf"): ImageFont.truetype(d + f, 20)
import shutil
ff = shutil.which("ffmpeg")
if not ff:
    import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe()
print("fonts ok, ffmpeg:", ff)
EOF
echo "setup complete"
