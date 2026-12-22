#!/bin/bash
# Memasang repo pihak lain dan paketnya. Jalankan di Git Bash:  bash pasang.sh
# Butuh: git, Python 3.12, Node.js, Blender 5.3. Boleh dijalankan ulang, yang sudah ada dilewati.
cd "$(dirname "$0")" || exit 1
PY="${PY:-$LOCALAPPDATA/Programs/Python/Python312/python.exe}"; [ -x "$PY" ] || PY=python3
BL="${BLENDER:-/d/Blender/5.3/blender.exe}"; gagal=""
coba(){ echo "== $1"; shift; "$@" || gagal="$gagal\n  - $*"; }
venv(){ ( cd "$1" && { [ -d .venv ] || "$PY" -m venv .venv; } && P=$(ls .venv/Scripts/python.exe .venv/bin/python 2>/dev/null | head -1) && shift && "$P" -m pip install -q --no-compile --disable-pip-version-check "$@" ); }
paket(){ ( cd "$1" && shift && npm "$@" --ignore-scripts --no-audit --no-fund --loglevel=error ); }

coba "Unduh 5 repo" git -c core.longpaths=true submodule update --init --depth 1
coba "squirrel-view" venv 06-Repo/squirrel-view numpy scipy numba opencv-python-headless OpenEXR scikit-image
coba "charbaby: PyTorch tanpa kartu grafis" venv 06-Repo/charbaby torch --index-url https://download.pytorch.org/whl/cpu
coba "charbaby: paket lain" venv 06-Repo/charbaby -e ".[dev,gpu]"
coba "humanoit" paket 06-Repo/humanoit ci
coba "three.js Bu Yati" paket Script/threejs install
# mesh-2-hair dilewati: butuh @vibegameengine/studio-engine yang tidak tersedia untuk umum
if [ -x "$BL" ]; then
  export BLENDER_USER_RESOURCES="$(pwd -W 2>/dev/null || pwd)/06-Repo/blender-user"; mkdir -p "$BLENDER_USER_RESOURCES"
  coba "MPFB untuk Blender" "$BL" --online-mode --command extension install -s -e mpfb
else echo "Blender tidak ditemukan di $BL. Isi BLENDER=<lokasi blender> lalu jalankan lagi."; fi
[ -z "$gagal" ] && echo "Selesai, semua terpasang." || { printf "Selesai, tetapi ini gagal:$gagal\n"; exit 1; }
