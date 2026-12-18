#!/bin/bash
# Try Tern on this PC in a window set up like a T100TA: 4 slow-generation cores, 2 GB, 1366x768, 32-bit UEFI, eMMC.
#   ./test.sh            start from the USB image (you can also install from there)
#   ./test.sh installed  start what you installed onto the pretend tablet
#   ./test.sh reset      wipe the pretend tablet
#
# HEADLESS=1 runs it without a window, for tests/vm.py. QEMU_EXTRA adds QEMU options.
# TERN_VM_DIR (default cache/vm) holds the pretend tablet's disk and sockets; a second VM needs its own,
# with a short path, since QEMU's socket paths are limited in length.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

vm_dir=${TERN_VM_DIR:-cache/vm}
mkdir -p "$vm_dir"

# The newest image, like `ls -t | head -1`.
iso=
for candidate in out/tern-*.iso; do
  if [ -e "$candidate" ] && { [ -z "$iso" ] || [ "$candidate" -nt "$iso" ]; }; then
    iso=$candidate
  fi
done

if [ "${1:-}" = reset ]; then
  rm -f "$vm_dir/emmc.img" "$vm_dir/vars.fd"
  echo 'The pretend tablet is blank again.'
  exit
fi
[ -e "$vm_dir/emmc.img" ] || truncate -s 32G "$vm_dir/emmc.img" # takes up space only as it fills
[ -e "$vm_dir/vars.fd" ] || cp cache/ovmf/OVMF32_VARS_4M.fd "$vm_dir/vars.fd"

# Not a pipe into grep -q: under pipefail, qemu dying of SIGPIPE would read as "no".
has() { grep -q "\"$1\"" <<< "$(qemu-system-x86_64 -device help 2> /dev/null)"; }

qemu_args=(
  -name Tern
  -machine 'q35,accel=kvm,vmport=off'
  -cpu 'Westmere,+movbe'
  -smp 4
  -m 2048
  -rtc base=utc
  -drive 'if=pflash,unit=0,format=raw,readonly=on,file=cache/ovmf/OVMF32_CODE_4M.fd'
  -drive "if=pflash,unit=1,format=raw,file=$vm_dir/vars.fd"
  -drive "id=emmc,if=none,format=raw,discard=unmap,file=$vm_dir/emmc.img"
  -device 'qemu-xhci,id=usb'
  -device usb-kbd
  -device usb-tablet
  -device virtio-multitouch-pci
  -nic 'user,model=virtio-net-pci'
  -device virtio-rng-pci
  -smbios 'type=1,manufacturer=QEMU,product=Tern test tablet'
)

case ${1:-live} in
  live)
    if [ -z "$iso" ]; then
      echo 'Build the image first: ./build.sh'
      exit 1
    fi
    qemu_args+=(
      -device sdhci-pci
      -device 'emmc,drive=emmc'
      -drive "id=stick,if=none,format=raw,readonly=on,file=$iso"
      -device 'usb-storage,bus=usb.0,drive=stick,removable=on,bootindex=0'
    )
    ;;
  # The PC firmware used here cannot start from eMMC (the tablet's can), so the same disk is offered as NVMe.
  # Tern finds its partitions by UUID, so it boots the same either way.
  installed) qemu_args+=(-device 'nvme,serial=tern,drive=emmc,bootindex=0') ;;
  *)
    sed -n '2,5p' "$0"
    exit 2
    ;;
esac

if [ "${HEADLESS:-}" ]; then
  # A root shell on the serial port, for tests/sh.py.
  debug_shell=$(cat tests/debug-shell.args)
  read -ra debug_shell_args <<< "$debug_shell"
  qemu_args+=(
    -display none
    -qmp "unix:$vm_dir/qmp.sock,server=on,wait=off"
    -serial "unix:$vm_dir/serial.sock,server=on,wait=off"
    "${debug_shell_args[@]}"
    -device 'VGA,edid=on,xres=1360,yres=768,vgamem_mb=32'
  )
elif has virtio-vga-gl; then
  qemu_args+=(-display 'gtk,gl=on,zoom-to-fit=off' -device 'virtio-vga-gl,edid=on,xres=1366,yres=768')
else
  qemu_args+=(-display 'gtk,zoom-to-fit=off' -device 'VGA,edid=on,xres=1360,yres=768,vgamem_mb=32')
fi

if qemu-system-x86_64 -audiodev help 2> /dev/null | grep -qx pipewire && [ -z "${HEADLESS:-}" ]; then
  qemu_args+=(-audiodev 'pipewire,id=snd' -device intel-hda -device 'hda-output,audiodev=snd')
fi

echo 'Keyboard and mouse go to the window when it has focus. Ctrl+Alt+G lets go of them.'
read -ra extra_args <<< "${QEMU_EXTRA:-}"
exec qemu-system-x86_64 "${qemu_args[@]}" "${extra_args[@]}"
