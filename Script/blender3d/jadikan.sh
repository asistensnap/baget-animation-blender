#!/bin/bash
# jadikan.sh folder_gambar waktu.json suara.wav|- hasil.mp4   -> gabung gambar, teks dialog, dan suara (1080x1920)
P="$LOCALAPPDATA/Programs/Python/Python312/python.exe"; D="$(cd "$(dirname "$0")" && pwd -W)"; T="$1/../_$(basename "$1")"; "$P" "$D/suasana.py" "$2" "$3" "$T.wav" && ffmpeg -v error -y -framerate 24 -i "$1/%04d.png" -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:3:3:0,format=yuv420p" -c:v libx264 -crf 14 -preset medium "$T.mp4" && cd "$D/../rig2d" && "$P" teks.py "$2" "$T.mp4" "$4" "$T.wav"
