#!/bin/bash
# Default container command: Python examples + reduced benchmark, then
# (unless SKIP_OCTAVE=1) the MATLAB tutorial under GNU Octave.
set -u
cd /tmp
python3 /opt/ukfm/docker/run_demo.py; py=$?
oc=0
if [ "${SKIP_OCTAVE:-0}" != "1" ]; then
  echo; echo "[demo] ===== MATLAB implementation under GNU Octave ====="
  octave-cli --no-gui --quiet --eval "run('/opt/ukfm/docker/octave_demo.m')"; oc=$?
fi
if [ $py -eq 0 ] && [ $oc -eq 0 ]; then echo "[demo] FINAL RESULT: PASS"; exit 0; fi
echo "[demo] FINAL RESULT: FAIL (python=$py octave=$oc)"; exit 1
