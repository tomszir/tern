#!/bin/bash
# Assembles the Tern system in /work/root (as root, inside the builder container; build.sh runs it).
# Debian comes from a cached bootstrap that is refreshed weekly or when packages.txt changes;
# Tern's own files go on with install/apply, the same script `tern update` uses.
#
#   build-rootfs.sh VERSION
set -euo pipefail

version=${1:?usage: build-rootfs.sh VERSION}
root=/work/root
base=/work/base
cache=/t/cache
debian_sources=(
  'deb http://deb.debian.org/debian trixie main contrib non-free non-free-firmware'
  'deb http://deb.debian.org/debian trixie-updates main contrib non-free non-free-firmware'
  'deb http://security.debian.org/debian-security trixie-security main contrib non-free non-free-firmware'
)
services=(greetd NetworkManager bluetooth systemd-timesyncd earlyoom tern-live fstrim.timer)
# The login screen lives on tty1 (Ctrl+Alt+F2 still gives a text login); the rest only cost time on a tablet.
masked=(getty@tty1.service NetworkManager-wait-online.service apt-daily.timer apt-daily-upgrade.timer man-db.timer e2scrub_all.timer)

die() {
  echo "error: $*" >&2
  exit 1
}

# Run a command inside the new system.
in_root() {
  chroot "$root" env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive "$@"
}

unmount() { umount -R "$root/proc" "$root/sys" "$root/dev" 2> /dev/null || true; }

bootstrap() {
  local id packages=() word
  id=$( (sed 's/#.*//' /t/packages.txt && date +%G-%V) | sha256sum | cut -d' ' -f1)
  [[ $(cat /work/base.id 2> /dev/null) == "$id" ]] && return
  # A trailing - in packages.txt means "never install"; mmdebstrap only wants the others.
  # shellcheck disable=SC2013 # the list is whitespace-separated words, not lines
  for word in $(sed 's/#.*//' /t/packages.txt); do
    [[ $word == *- ]] || packages+=("$word")
  done
  echo "Installing ${#packages[@]} packages and what they need"
  rm -rf "${base:?}"
  mkdir -p /work/debs
  # shellcheck disable=SC2016 # $1 is expanded by mmdebstrap's hook shell
  mmdebstrap --variant=minbase --format=directory \
    --aptopt='APT::Install-Recommends "false"' --aptopt='Acquire::Retries "4"' \
    --dpkgopt='path-exclude=/usr/share/doc/*' --dpkgopt='path-include=/usr/share/doc/*/copyright' \
    --dpkgopt='path-exclude=/usr/share/info/*' --dpkgopt='force-unsafe-io' \
    --setup-hook='mkdir -p "$1/var/cache/apt/archives"; cp -n /work/debs/*.deb "$1/var/cache/apt/archives/" 2>/dev/null || true' \
    --customize-hook='cp -n "$1"/var/cache/apt/archives/*.deb /work/debs/ 2>/dev/null || true' \
    --skip=download/empty --skip=essential/unlink --skip=cleanup/apt/cache \
    --include="$(
      IFS=,
      echo "${packages[*]}"
    )" trixie "$base" "${debian_sources[@]}"
  echo "$id" > /work/base.id
}

debian() {
  cp -a "$base" "$root"
  sed -i '/force-unsafe-io/d' "$root"/etc/dpkg/dpkg.cfg.d/* # only for speed while building
  find "$root/var/cache/apt/archives" -name '*.deb' -delete
  cat > "$root/etc/apt/sources.list.d/debian.sources" << 'EOF'
Types: deb
URIs: http://deb.debian.org/debian
Suites: trixie trixie-updates
Components: main contrib non-free non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg

Types: deb
URIs: http://security.debian.org/debian-security
Suites: trixie-security
Components: main contrib non-free non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg
EOF
  : > "$root/etc/apt/sources.list"
}

# Things only the image gets; `tern update` leaves them as they are.
image_only() {
  rsync -rlp --chown=root:root "$cache/swayfx/" "$cache/fuzzel/" "$root/"
  rsync -r --chown=root:root "$cache/adw/" "$root/usr/share/themes/"
  install -Dm644 -t "$root/usr/share/fonts/truetype/tern" "$cache/nerd/SymbolsNerdFontMono-Regular.ttf"
  /t/install/lite-xl "$root" "$cache"
  in_root dpkg-divert --quiet --local --no-rename --add /usr/lib/os-release
  ln -sfn ../usr/lib/os-release "$root/etc/os-release"
}

# The source of `tern update`: a clone of this repo at the commit being built.
source_clone() {
  # The checkout belongs to the person building, not to root in this container. Git drops
  # -c settings for the other end of a local clone, so this goes in a config file instead.
  local trust=/work/gitconfig
  printf '[safe]\n\tdirectory = *\n' > "$trust"
  local git=(env GIT_CONFIG_GLOBAL="$trust" git)
  if ! "${git[@]}" -C /t rev-parse --git-dir > /dev/null 2>&1; then
    echo 'warning: not a git checkout, so the image cannot update itself' >&2
    return
  fi
  if [[ $("${git[@]}" -C /t status --porcelain) ]]; then
    echo 'warning: uncommitted changes are in the image, but its /opt/tern is the last commit' >&2
  fi
  rm -rf "${root:?}/opt/tern"
  "${git[@]}" clone --quiet --depth 1 "file:///t" "$root/opt/tern"
  git -C "$root/opt/tern" remote set-url origin https://github.com/tomszir/tern.git
  chown -R root:root "$root/opt/tern"
  # A fresh system already has what every migration so far would do.
  install -d "$root/var/lib/tern/migrations"
  local migration
  for migration in /t/migrations/system/*.sh; do
    if [[ -e $migration ]]; then touch "$root/var/lib/tern/migrations/$(basename "$migration")"; fi
  done
}

identity() {
  echo tern > "$root/etc/hostname"
  printf '127.0.0.1  localhost\n127.0.1.1  tern\n::1        localhost ip6-localhost ip6-loopback\n' > "$root/etc/hosts"
  : > "$root/etc/motd"
  printf 'en_US.UTF-8 UTF-8\nen_GB.UTF-8 UTF-8\n' > "$root/etc/locale.gen"
  in_root locale-gen > /dev/null
  echo 'LANG=en_US.UTF-8' > "$root/etc/default/locale"
  ln -sfn /usr/share/zoneinfo/Etc/UTC "$root/etc/localtime"
  echo 'grub-efi-ia32 grub2/force_efi_extra_removable boolean true' | in_root debconf-set-selections
}

# State the desktop and the login screen share
shared_state() {
  in_root groupadd --system tern-desk
  in_root usermod -aG tern-desk,video,render _greetd
  install -d -m2775 "$root/var/lib/tern"
  echo tern > "$root/var/lib/tern/theme"
  : > "$root/var/lib/tern/last-user"
  in_root chgrp -R tern-desk /var/lib/tern
  chmod 664 "$root"/var/lib/tern/theme "$root"/var/lib/tern/last-user
}

boot_and_services() {
  in_root plymouth-set-default-theme tern
  in_root systemctl enable -q "${services[@]}"
  in_root systemctl disable -q blueman-mechanism # starts by itself when Bluetooth settings open
  in_root systemctl mask -q "${masked[@]}"
  in_root systemctl set-default -q graphical.target
  in_root systemctl --global enable -q pipewire.socket pipewire-pulse.socket wireplumber.service || true
  in_root update-initramfs -u -k all
}

# Nothing personal or stale goes into the image.
clean() {
  find "$root/var/lib/apt/lists" -type f -delete
  find "$root/var/log" -type f -delete
  find "$root/tmp" -mindepth 1 -delete
  : > "$root/etc/machine-id"
  rm -f "$root/var/lib/dbus/machine-id" "$root/etc/resolv.conf"
  ln -s /run/NetworkManager/resolv.conf "$root/etc/resolv.conf"
}

unmount
findmnt -rno TARGET | grep -q "^$root/" && die "something is still mounted under $root"
rm -rf "${root:?}"

bootstrap
debian
for fs in proc sys dev; do
  mount --rbind "/$fs" "$root/$fs"
  mount --make-rslave "$root/$fs"
done
trap unmount EXIT

image_only
source_clone
/t/install/apply "$root"
identity
shared_state
boot_and_services
clean

unmount
trap - EXIT
# shellcheck disable=SC2016 # dpkg-query's own format, not shell
chroot "$root" dpkg-query -W -f '${Package} ${Version}\n' > /t/out/packages-installed.txt
chown -R "$OWNER" /t/out
echo "Tern $version: $(du -sxh "$root" | cut -f1)"
