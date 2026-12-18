#!/bin/sh
# Builds a newer fuzzel than Debian's: the selected row can have round corners.
#
#   Run by ./build.sh bar, in a debian:trixie container with the repo at /t and OWNER=uid:gid.
set -eu

export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends git ca-certificates build-essential meson ninja-build pkgconf scdoc libfcft-dev libtllist-dev \
  libpixman-1-dev libwayland-dev wayland-protocols libxkbcommon-dev libcairo2-dev libpng-dev libfontconfig-dev librsvg2-dev > /dev/null

cd /tmp
git clone -q --depth 1 -b 1.14.1 https://codeberg.org/dnkl/fuzzel
git -C fuzzel rev-parse HEAD
cd fuzzel
# Debian has pixman 0.44; 0.46 is only needed for 16-bit surfaces, which stay off here
sed -i "s/version: '>=0.46.0'/version: '>=0.44.0'/" meson.build
CFLAGS='-DPIXMAN_a16b16g16r16=PIXMAN_FORMAT_BYTE(64,PIXMAN_TYPE_ABGR,16,16,16,16)' meson setup b --prefix=/usr/local --buildtype=release -Dwerror=false -Dsvg-backend=librsvg -Denable-cairo=enabled | tail -25
if ! ninja -C b > /tmp/log 2>&1; then
  tail -40 /tmp/log
  exit 1
fi

install -Dsm755 b/fuzzel /t/cache/fuzzel/usr/local/bin/fuzzel
install -Dm644 LICENSE /t/cache/fuzzel/usr/share/doc/tern/fuzzel-LICENSE
# For the build log: the options this version has, and what the binary links against.
grep -nE 'selection-radius|placeholder|image-size|icon' doc/fuzzel.ini.5.scd | head -30
ldd /t/cache/fuzzel/usr/local/bin/fuzzel | awk '{print $1}' | tr '\n' ' '
chown -R "$OWNER" /t/cache/fuzzel
