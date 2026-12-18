#!/bin/bash
# Rebuild quickly, start the headless test tablet and take a picture once the desktop is up.
#
#   tests/cycle.sh [boot|build] [live|installed] [SECONDS]
#   "boot" skips the rebuild; the picture is taken after SECONDS (default 40).
# No strict mode: the picture is taken even if starting the VM went wrong, to show how.
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1

if [ "$1" != boot ]; then
  if ! (./build.sh system && SQUASH_LEVEL=3 ./build.sh image) > cache/build.log 2>&1; then
    tail -20 cache/build.log
    exit 1
  fi
fi
HEADLESS=1 setsid -f ./test.sh "${2:-live}" > cache/vm.log 2>&1
sleep "${3:-40}"
python3 tests/vm.py shot now
