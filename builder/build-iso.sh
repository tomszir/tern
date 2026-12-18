#!/bin/bash
# Turns the assembled system into a USB image that starts on 32-bit UEFI, 64-bit UEFI and old BIOS machines.
#
#   build-iso.sh VERSION      (in tern-builder, with the tern-work volume on /work)
set -euo pipefail

version=${1:?usage: build-iso.sh VERSION}
root=/work/root
iso=/work/iso
name=tern-$version-t100ta.iso

# The console colours and cursor setting the installed system boots with, so the live
# session's text screens look the same.
vt=$(grep -o 'vt\.[a-z_]*=[^ "]*' "$root/etc/default/grub" | tr '\n' ' ')

rm -rf "${iso:?}"
mkdir -p "$iso/live" "$iso/boot/grub/themes" "$iso/EFI/BOOT"
cp -L "$root"/boot/vmlinuz-* "$iso/live/vmlinuz"
cp -L "$root"/boot/initrd.img-* "$iso/live/initrd.img"
mksquashfs "$root" "$iso/live/filesystem.squashfs" -comp zstd -Xcompression-level "${SQUASH_LEVEL:-19}" \
  -b 256K -noappend -quiet -no-progress
cp -r "$root/boot/grub/themes/tern" "$iso/boot/grub/themes/"
# GRUB finds the stick by this file, whatever the firmware calls the drive.
echo "$version" > "$iso/.tern"

cat > "$iso/boot/grub/grub.cfg" << EOF
search --no-floppy --file --set=root /.tern
insmod all_video
insmod gfxterm
insmod png
insmod gfxmenu
for f in tern-sans-regular-16 tern-sans-medium-20 tern-mono-16; do loadfont (\$root)/boot/grub/themes/tern/\$f.pf2; done
set gfxmode=auto
set gfxpayload=keep
terminal_output gfxterm
set theme=(\$root)/boot/grub/themes/tern/theme.txt
set timeout=6
set default=0
set opts="boot=live quiet splash loglevel=3 udev.log_level=3 ${vt% }"
menuentry "Start Tern" { linux /live/vmlinuz \$opts; initrd /live/initrd.img; }
menuentry "Start Tern, freeze protection on" { linux /live/vmlinuz \$opts intel_idle.max_cstate=1; initrd /live/initrd.img; }
menuentry "Start Tern, basic graphics" { linux /live/vmlinuz boot=live nomodeset tern.safe; initrd /live/initrd.img; }
menuentry "Tablet setup (BIOS)" { fwsetup; }
EOF

# Plain loaders in the standard folder as well, so copying the files onto a FAT32 stick works too.
early=/work/early.cfg
# shellcheck disable=SC2016 # $root is a GRUB variable
printf '%s\n' 'search --no-floppy --file --set=root /.tern' 'set prefix=($root)/boot/grub' \
  'configfile ($root)/boot/grub/grub.cfg' > "$early"
for target in i386-efi:BOOTIA32.EFI x86_64-efi:BOOTX64.EFI; do
  grub-mkstandalone -O "${target%%:*}" -o "$iso/EFI/BOOT/${target##*:}" --locales= --themes= --fonts= \
    "boot/grub/grub.cfg=$early"
done

grub-mkrescue -o "/t/out/$name" --product-name=Tern --product-version="$version" "$iso" -- -volid TERN 2>&1 | tail -4
cd /t/out
sha256sum "$name" > "$name.sha256"
chown "$OWNER" "$name" "$name.sha256"
ls -la "$name" "$name.sha256"
