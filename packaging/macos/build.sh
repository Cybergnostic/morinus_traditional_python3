#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
ROOT="$PWD"
ARCH="$(uname -m)"
mkdir -p build dist

# Compile the native Swiss Ephemeris module for this runner's architecture.
(cd SWEP/src && python setup.py build_ext --build-lib "$ROOT" --build-temp "$ROOT/build/swe")
python -c 'import sweastrology; print("Swiss Ephemeris native module loaded")'

# The offline atlas is generated rather than stored in git.
python tools/build_atlas.py
test -s Res/atlas.db

# What a new user starts with: the sample chart and the default settings. Only
# the private build (PRIVATE_DATA=1) has my own settings, charts and places.
SEED="$ROOT/build/seed"
rm -rf "$SEED"
mkdir -p "$SEED/Opts" "$SEED/Hors"
cp -R Res "$SEED/Res"
if [ "${PRIVATE_DATA:-}" = 1 ]; then
  test "$(find Opts -name '*.opt' -type f | wc -l | tr -d ' ')" -gt 0
  cp -R Opts/. "$SEED/Opts"
  cp -R Hors/. "$SEED/Hors"
else
  cp Hors/Morinus.hor "$SEED/Hors"
  rm -f "$SEED/Res/placedb.dat"
fi
touch "$SEED/Opts/.keep"

python - <<'PY'
from PIL import Image
image = Image.open("Res/morinus-icon.png")
image.save("build/morinus.icns", format="ICNS")
PY

python -m PyInstaller --noconfirm --clean --windowed --onedir \
  --name Morinus --icon "$ROOT/build/morinus.icns" \
  --paths "$ROOT" --hidden-import morinus --collect-all timezonefinder --collect-data tzdata \
  --add-data "$SEED/Res:Res" --add-data "$ROOT/SWEP/Ephem:SWEP/Ephem" \
  --add-data "$SEED/Hors:Hors" --add-data "$SEED/Opts:Opts" \
  --distpath dist --workpath build/pyinstaller --specpath build \
  packaging/macos/launcher.py

APP="dist/Morinus.app"
test -d "$APP"
test -x "$APP/Contents/MacOS/Morinus"
codesign --force --deep --sign - "$APP"
VERSION="${VERSION:-dev}"
VERSION="${VERSION#v}"
DMG="dist/MorinusTraditional-${VERSION}-macos-${ARCH}.dmg"
hdiutil create -volname "Morinus Traditional" -srcfolder "$APP" -ov -format UDZO "$DMG"
echo "Created $DMG"
