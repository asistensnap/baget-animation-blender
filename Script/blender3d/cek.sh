#!/bin/bash
# cek.sh lebar spp bingkai1 bingkai2 ... : render beberapa bingkai, dua proses bersamaan, lalu jejerkan
S="$HOME/AppData/Local/Temp/claude/s/376918098696/scratchpad/b3d"; BL=/d/Blender/5.3/blender.exe; W=$1; P=$2; shift 2; a=""; b=""; k=0; for i in "$@"; do if [ $((k%2)) = 0 ]; then a="$a$i,"; else b="$b$i,"; fi; k=$((k+1)); rm -f "$S/cek/$(printf %04d $i).png"; done
r(){ [ -n "$1" ] && T=2 LEBAR=$W SPP=$P $BL -b "$S/film.blend" --python render3d.py -- "$S/waktu.json" "$S/cek" $1 0 2>&1 | grep -E "^frame|Error|File|line"; }; r "$a" & r "$b" & wait
I=(); for i in "$@"; do I+=(-i "$S/cek/$(printf %04d $i).png"); done; if [ $k -gt 1 ]; then ffmpeg -v error -y "${I[@]}" -filter_complex hstack=$k "$S/f.png"; else cp "$S/cek/$(printf %04d $1).png" "$S/f.png"; fi
