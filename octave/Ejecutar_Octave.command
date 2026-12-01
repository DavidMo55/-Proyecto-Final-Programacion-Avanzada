#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
OCTAVE_BIN="${PROYECTO_OCTAVE:-octave-cli}"
exec "$OCTAVE_BIN" --no-init-file --no-site-file --no-history --quiet --eval "addpath('octave'); ejecutar_octave(true);"
