#!/bin/bash
# Put screenshots side by side, two to a row.
#
#   tests/grid.sh OUT A B C D   reads cache/vm/A.png and so on, writes cache/vm/OUT.png
# No strict mode: errors come from Python inside the container, which says what is wrong.

out=$1
shift
docker run --rm -v "$PWD/cache/vm:/v" tern-builder python3 -c "
import sys
from PIL import Image
names = sys.argv[2:]
grid = Image.new('RGB', (1840, (len(names) + 1) // 2 * 522), '#444')
for i, name in enumerate(names):
    shot = Image.open(f'/v/{name}.png').convert('RGB')
    shot.thumbnail((916, 518), Image.LANCZOS)
    grid.paste(shot, (i % 2 * 922, i // 2 * 522))
grid.save(f'/v/{sys.argv[1]}.png')" "$out" "$@"
