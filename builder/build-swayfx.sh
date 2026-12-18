#!/bin/sh
# Builds SwayFX (Sway plus rounded corners) against Debian's own wlroots.
#
#   Run by ./build.sh fx, in a debian:trixie container with the repo at /t and OWNER=uid:gid.
set -eu

export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends git ca-certificates build-essential meson ninja-build pkgconf scdoc \
  libwlroots-0.18-dev wayland-protocols libwayland-dev libjson-c-dev libpcre2-dev libpango1.0-dev libcairo2-dev \
  libgdk-pixbuf-2.0-dev libevdev-dev libinput-dev libxkbcommon-dev libsystemd-dev libgles-dev libegl-dev libdrm-dev \
  libpixman-1-dev libxcb-icccm4-dev libxcb1-dev libudev-dev libgbm-dev > /dev/null

cd /tmp
git clone -q --depth 1 -b 0.3 https://github.com/wlrfx/scenefx
git clone -q --depth 1 -b 0.5.1 https://github.com/WillPower3309/swayfx
git -C scenefx rev-parse HEAD
git -C swayfx rev-parse HEAD

# scenefx goes into Tern's private library directory, both in the output and here so swayfx can build against it.
cd scenefx
meson setup b --prefix=/usr --libdir=lib/tern -Dexamples=false --buildtype=release > /dev/null
ninja -C b > /dev/null
DESTDIR=/t/cache/swayfx ninja -C b install > /dev/null
ninja -C b install > /dev/null

cd ../swayfx
PKG_CONFIG_PATH=/usr/lib/tern/pkgconfig meson setup b --prefix=/usr --buildtype=release -Dwerror=false -Dman-pages=disabled -Dtray=disabled \
  -Dswaybar=false -Dswaynag=false -Ddefault-wallpaper=false -Dbash-completions=false -Dzsh-completions=false -Dfish-completions=false \
  -Dc_link_args=-Wl,-rpath,/usr/lib/tern | tail -30
if ! ninja -C b > /tmp/log 2>&1; then
  tail -40 /tmp/log
  exit 1
fi
install -Dsm755 b/sway/sway /t/cache/swayfx/usr/lib/tern/swayfx
install -Dm644 LICENSE /t/cache/swayfx/usr/share/doc/tern/swayfx-LICENSE

cd /t/cache/swayfx
rm -rf usr/include usr/lib/tern/pkgconfig
find . -type f -print0 | xargs -0 ls -la
# Shows that swayfx found the scenefx built above (and any library it did not find); set -e stops here if neither shows.
ldd usr/lib/tern/swayfx | grep -iE "scenefx|not found"
chown -R "$OWNER" /t/cache/swayfx
