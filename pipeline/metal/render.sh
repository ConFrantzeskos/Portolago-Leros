#!/usr/bin/env bash
# Run from any directory. Outputs and intermediates stay in the ignored work folder.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
mode="${1:-preview}"
python="${PYTHON:-python3}"
blender="${BLENDER:-blender}"
score="${SCORE:-$root/blender/music/score.wav}"
camera="${FLIGHT:-$here/flight.bin}"
case "$mode" in
    preview|film) ;;
    *) echo "Usage: bash pipeline/metal/render.sh [preview|film]" >&2; exit 2 ;;
esac
if [[ "$mode" == film && ! -f "$score" ]]; then
    echo "Download the soundtrack with python3 scripts/download.py score" >&2
    exit 1
fi
for tool in "$blender" "$python" clang++ ffmpeg; do
    command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
"$python" -c 'import numpy'
mkdir -p "$here/work"
cp "$here"/{stage.py,prepare.py,export.py,angles.py,setting.npz,flight.mm,film.metal} "$here/work/"
cp "$camera" "$here/work/flight.bin"
cd "$here/work"
"$blender" -b --factory-startup --disable-autoexec "$root/blender/Market.blend" \
    --python-exit-code 1 --python export.py
"$python" stage.py
"$python" prepare.py
clang++ -std=c++17 -O3 -fobjc-arc -framework Metal -framework Foundation flight.mm -o film

if [[ "$mode" == preview ]]; then
    ./film 640 0 1 1 4 4 1024 | ffmpeg -y -hide_banner -loglevel error \
        -f rawvideo -pix_fmt rgba -s 640x360 -i - -frames:v 1 preview.png
    echo "Preview written to $PWD/preview.png"
    exit 0
fi

master=Mercato_di_Portolago.mp4
./film 2880 0 3600 1 4 192 8192 | ffmpeg -y -nostdin -hide_banner -loglevel warning \
    -f rawvideo -pix_fmt rgba -s 2880x1620 -framerate 30 -i - -i "$score" \
    -f ffmetadata -i "$here/../chapters.txt" -map 0:v -map 1:a -map_chapters 2 \
    -vf "scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 \
    -preset veryfast -threads 6 -crf 14 -g 60 -c:a aac -b:a 256k -ar 48000 -t 120 \
    -metadata:s:a:0 handler_name="Arc of Light" -metadata title="Mercato di Portolago · Lakki, Leros" \
    -movflags +faststart "$master"

# Two-pass 720p distribution encode. Retain the AAC soundtrack and chapter times.
video=(-vf scale=1280:720:flags=lanczos -c:v libx264 -threads 6 -preset medium -g 60 -b:v 1450k)
ffmpeg -y -v warning -i "$master" "${video[@]}" -pass 1 -an -f null /dev/null
ffmpeg -y -v warning -i "$master" "${video[@]}" -pass 2 -c:a copy -map_chapters 0 \
    -movflags +faststart Mercato_di_Portolago_720p.mp4
echo "Both films are in $PWD"
