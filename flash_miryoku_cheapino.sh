#!/usr/bin/env bash
set -euo pipefail

qmk flash -c \
  -kb cheapino \
  -km manna-harbour_miryoku \
  -e MIRYOKU_ALPHAS=QWERTY \
  -e MIRYOKU_CLIPBOARD=MAC
