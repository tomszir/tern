#!/bin/sh
# Compiles Tern Mono and Tern Sans, then trims them to the scripts a tablet needs.
#
#   Run by ./build.sh font, in the tern-font container (the Iosevka source at /w, the repo at /t).
set -eu

unicodes='0020-024F,0250-02FF,0300-036F,0370-03FF,0400-052F,1E00-1EFF,2000-206F,2070-209F,20A0-20BF,2100-214F,2150-218F,2190-21FF,2200-22FF,2300-23FF,2500-25FF,2600-266F,2713-2718,2800-28FF,E0A0-E0D4,FB01-FB02,1FB00-1FBAF'

cd /w
cp /t/fonts/private-build-plans.toml private-build-plans.toml
npm run build -- ttf::TernMono ttf::TernSans
mkdir -p /t/assets/fonts
for f in dist/TernMono/TTF/*.ttf dist/TernSans/TTF/*.ttf; do
  python3 -I -m fontTools.subset "$f" --output-file="/t/assets/fonts/$(basename "$f")" \
    --unicodes="$unicodes" \
    --layout-features='ccmp,locl,mark,mkmk,kern,frac,sups,subs' --hinting --name-IDs='*' --notdef-outline --glyph-names
done
cp LICENSE.md /t/assets/fonts/OFL.txt
ls -la /t/assets/fonts
