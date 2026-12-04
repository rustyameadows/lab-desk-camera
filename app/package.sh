#!/bin/sh
set -eu
umask 022
app_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
destination=${1:-.}
mkdir -p "$destination"
stage=$(mktemp -d)
chmod 755 "$stage"
trap 'rm -rf "$stage"' EXIT
app_id=io.github.rustyameadows.LabDeskCamera
assets="$stage/usr/share/lab-desk-camera"
mkdir -p "$assets" "$stage/DEBIAN" "$stage/usr/bin" "$stage/usr/share/applications" "$stage/usr/share/icons/hicolor/256x256/apps"
for f in camera.py lab_desk_camera.py style.css lab-desk-camera.png; do
    install -m644 "$app_dir/$f" "$assets/$f"
done
cat > "$stage/usr/bin/lab-desk-camera" <<'LAUNCH'
#!/bin/sh
exec /usr/bin/python3 /usr/share/lab-desk-camera/lab_desk_camera.py "$@"
LAUNCH
chmod 755 "$stage/usr/bin/lab-desk-camera"
install -m644 "$app_dir/$app_id.desktop" "$stage/usr/share/applications/"
install -m644 "$app_dir/lab-desk-camera.png" "$stage/usr/share/icons/hicolor/256x256/apps/$app_id.png"
cat > "$stage/DEBIAN/control" <<'CONTROL'
Package: lab-desk-camera
Version: 0.1.2
Architecture: all
Maintainer: Lab Desk Camera contributors
Section: graphics
Priority: optional
Depends: python3 (>= 3.10), python3-gi, python3-pil (>= 9.1), gir1.2-gtk-4.0 (>= 4.10), gir1.2-gstreamer-1.0, gstreamer1.0-plugins-good, gstreamer1.0-plugins-base
Description: Capture companion for the Lab Desk Camera
 Native GTK application for live USB preview, image adjustments, and
 full-resolution JPEG capture from the Lab Desk Camera.
CONTROL
dpkg-deb --root-owner-group --build "$stage" "$destination/lab-desk-camera_0.1.2_all.deb"
