#!/bin/sh
set -eu
umask 022
app_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
data_dir=${XDG_DATA_HOME:-"$HOME/.local/share"}
assets="$data_dir/lab-desk-camera"
app_id=io.github.rustyameadows.LabDeskCamera
mkdir -p "$assets" "$data_dir/applications" "$data_dir/icons/hicolor/256x256/apps"
for f in camera.py lab_desk_camera.py style.css lab-desk-camera.png; do
    install -m644 "$app_dir/$f" "$assets/$f"
done
install -m644 "$app_dir/lab-desk-camera.png" "$data_dir/icons/hicolor/256x256/apps/$app_id.png"
/usr/bin/python3 - "$assets/lab_desk_camera.py" "$app_dir/$app_id.desktop" "$data_dir/applications/$app_id.desktop" <<'PY'
from pathlib import Path
import sys
program, source, destination = map(Path, sys.argv[1:])
arg = str(program.resolve()).replace('%', '%%')
for character in ('\\', '"', '$', chr(96)):
    arg = arg.replace(character, '\\' + character)
entry = source.read_text().replace('Exec=lab-desk-camera', 'Exec=/usr/bin/python3 "' + arg.replace('\\','\\\\') + '"')
destination.write_text(entry)
PY
