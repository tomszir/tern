#!/bin/bash
# Builds the Tern USB image. Needs only Docker.
#
#   ./build.sh            the image, compiling SwayFX and fuzzel first if they are missing
#   ./build.sh STAGE      one stage: font, fx, bar, art, system or image
#
# font and art regenerate the committed files in assets/: run them after changing the
# font plans or builder/build-art.py, and commit the result.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

VERSION=$(< VERSION)
OWNER=$(id -u):$(id -g)
# Fonts carry a timestamp; a fixed one keeps rebuilt assets byte-identical.
SOURCE_DATE_EPOCH=1765929600

die() {
  echo "error: $*" >&2
  exit 1
}

run() { docker run --rm -e OWNER="$OWNER" -v "$PWD:/t" "$@"; }
run_as_me() { run -u "$OWNER" -e HOME=/tmp -e SOURCE_DATE_EPOCH="$SOURCE_DATE_EPOCH" "$@"; }

# fetch URL FILE SHA256: download once and check it
fetch() {
  local url=$1 file=$2 sum=$3
  [[ -e $file ]] && return
  echo "Downloading $(basename "$file")"
  curl -fL --retry 3 -o "$file.part" "$url"
  echo "$sum  $file.part" | sha256sum -c --quiet || die "$file does not match its checksum"
  mv "$file.part" "$file"
}

downloads() {
  mkdir -p cache/lucide cache/nerd cache/adw
  fetch https://registry.npmjs.org/lucide-static/-/lucide-static-1.94.0.tgz cache/lucide.tgz \
    87657154b89374c1d11842cfe2e86f128d5a0991ef28324e6442d8b1ec8fe124
  fetch https://github.com/ryanoasis/nerd-fonts/releases/download/v3.5.1/NerdFontsSymbolsOnly.tar.xz cache/nerd.tar.xz \
    01172f37db8543edb102e5cb5c64101c9f4686630804d49b419aa07b23a69996
  fetch https://github.com/lassekongo83/adw-gtk3/releases/download/v6.5/adw-gtk3v6.5.tar.xz cache/adw.tar.xz \
    a81780fadfc432be0fc3d89c4ebb41aa28e4f032d42c36f9789c57dd10cfa41c
  tar xzf cache/lucide.tgz -C cache/lucide
  tar xJf cache/nerd.tar.xz -C cache/nerd
  tar xJf cache/adw.tar.xz -C cache/adw
}

font() {
  fetch https://github.com/be5invis/Iosevka/archive/refs/tags/v34.9.2.tar.gz cache/iosevka.tar.gz \
    fee25d33d0010362aaf4de0057c2f2ccb1c9f4d678e03a5f78f7596818abe1d3
  if [[ ! -d cache/iosevka/packages ]]; then
    mkdir -p cache/iosevka
    tar xzf cache/iosevka.tar.gz -C cache/iosevka --strip-components=1
  fi
  docker build -q -t tern-font -f builder/font.Dockerfile builder
  if [[ ! -d cache/iosevka/node_modules ]]; then
    run_as_me -v "$PWD/cache/iosevka:/w" -w /w tern-font npm ci --no-audit --no-fund
  fi
  run_as_me -v "$PWD/cache/iosevka:/w" tern-font /t/builder/build-font.sh
}

fx() { run debian:trixie /t/builder/build-swayfx.sh; }
bar() { run debian:trixie /t/builder/build-fuzzel.sh; }

art() {
  downloads
  run_as_me tern-builder python3 /t/builder/build-art.py
}

system() {
  downloads
  run --cap-add SYS_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined \
    -v tern-work:/work tern-builder /t/builder/build-rootfs.sh "$VERSION"
}

image() { run -e SQUASH_LEVEL -v tern-work:/work tern-builder /t/builder/build-iso.sh "$VERSION"; }

mkdir -p cache out
docker build -q -t tern-builder -f builder/Dockerfile builder > /dev/null
case ${1:-all} in
  all)
    [[ -e cache/swayfx/usr/lib/tern/swayfx ]] || fx
    [[ -e cache/fuzzel/usr/local/bin/fuzzel ]] || bar
    system
    image
    ;;
  font | fx | bar | art | system | image) "$1" ;;
  *)
    sed -n '2,8s/^# \{0,1\}//p' "$0"
    exit 2
    ;;
esac
