#!/bin/bash
# Starts OptiScan from this folder on a Mac, in its own window, with the scans and settings of the installed application.
# The first start makes a Python environment here (.venv) and downloads what the program needs; later starts are quick.
set -e
cd "$(dirname "$0")"
PY=.venv/bin/python
if [ ! -f .venv/ready ]; then
  FOUND=
  for p in python3.13 python3.12 python3.11 /opt/homebrew/bin/python3.13 /usr/local/bin/python3.13 \
           /Library/Frameworks/Python.framework/Versions/3.1[123]/bin/python3 python3; do
    if command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys; sys.exit(not (3, 11) <= sys.version_info[:2] <= (3, 13))' 2>/dev/null; then FOUND=$p; break; fi
  done
  if [ -z "$FOUND" ]; then
    echo "Python 3.11, 3.12 or 3.13 is needed. Install 3.13 from https://www.python.org/downloads/ and run this again."
    exit 1
  fi
  echo "First start: setting up, a few minutes..."
  "$FOUND" -m venv .venv
  $PY -m pip install --quiet --upgrade pip
  $PY -m pip install --quiet numpy Pillow pyusb pywebview libusb-package
  if [ "$(uname -m)" = x86_64 ]; then ORT="onnxruntime==1.23.2"; else ORT=onnxruntime; fi  # the last one made for Intel Macs
  $PY -m pip install --quiet "$ORT" || echo "Note: onnxruntime could not be installed; dust repair will not work."
  touch .venv/ready
fi
# The models of the dust repair and of turning frames upright: those inside the installed application
MODELS="${OPTISCAN_APP:-/Applications/OptiScan 135.app}/Contents/Resources/models"
mkdir -p local/models
for m in "$MODELS"/*.onnx; do
  [ -f "$m" ] && [ ! -e "local/models/$(basename "$m")" ] && cp "$m" local/models/ || true
done
ls local/models/*.onnx >/dev/null 2>&1 || echo "Note: OptiScan 135 is not in Applications, so dust repair and turning frames upright are off."
exec $PY packaging/optiscan_app.py
