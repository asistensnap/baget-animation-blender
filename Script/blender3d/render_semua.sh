#!/bin/bash
# render_semua.sh film.blend waktu.json folder lebar spp   -> bisa dijalankan lagi untuk melanjutkan
B=/d/Blender/5.3/blender.exe; cd "$(dirname "$0")"; r(){ LANJUT=1 T=2 LEBAR=$4 SPP=$5 $B -b "$1" --python render3d.py -- "$2" "$3" $6 999 2 2>&1 | grep -E --line-buffered "^frame|Error|Traceback|memory" >> "$3.log"; }
r "$@" 0 & r "$@" 1 & wait; echo selesai "$(ls "$3" | wc -l)" gambar
