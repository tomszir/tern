# Testing

How to try Tern in a VM set up like the tablet, by hand or from scripts.

## By hand

```sh
./test.sh              # the USB image (you can install from there)
./test.sh installed    # what you installed onto the pretend tablet
./test.sh reset        # blank the pretend tablet
```

The VM has 4 cores, 2 GB, a 1366×768 screen, 32-bit UEFI firmware, an eMMC disk and a touchscreen. Its firmware cannot start from eMMC, so `installed` offers the same disk as NVMe; Tern finds its partitions by UUID either way. The USB session's password is `tern`.

It cannot stand in for the battery, the backlight, the rotation sensor, Bluetooth or the real Wi-Fi chip. Say so when a change depends on them.

## From scripts

`HEADLESS=1 ./test.sh` starts the VM without a window, with a QMP socket and a root shell on a serial socket (through a systemd credential in `tests/debug-shell.args`). Then:

```sh
python3 tests/vm.py key ret sleep 50 type tern key ret sleep 25 shot desktop   # cache/vm/desktop.png
python3 tests/vm.py click 1160,177 swipe "680,766>680,420"
python3 tests/sh.py 'journalctl -b -p warning'          # as root
python3 tests/sh.py --user 'swaymsg -t get_tree'        # in the desktop session
```

`tests/cycle.sh` rebuilds quickly, boots headless and takes a picture. Set `TERN_VM_DIR` to keep a second VM's files elsewhere; unix socket paths must stay under 108 characters.

Commands started through `tests/sh.py --user` are outside the logged-in session, so NetworkManager and polkit treat them as remote. To test something as the user would, start it in the session: `tests/sh.py --user "swaymsg exec 'tern panel wifi'"`.

## Copying a change in

A script under `rootfs/usr/lib/tern` can be tried without a rebuild by writing it into the VM through `tests/sh.py` (base64 in chunks), then restarting whatever uses it.

## Simulated Wi-Fi

```sh
python3 tests/sh.py 'modprobe mac80211_hwsim radios=3; sleep 3
  nmcli dev set wlan1 managed no; nmcli dev set wlan2 managed no
  printf "network={\nssid=\"Cliff House\"\nmode=2\nfrequency=2437\nkey_mgmt=WPA-PSK\npsk=\"sandeels42\"\n}\n" > /tmp/ap.conf
  printf "network={\nssid=\"Harbour Cafe\"\nmode=2\nfrequency=2462\nkey_mgmt=NONE\n}\n" > /tmp/ap2.conf
  wpa_supplicant -B -i wlan1 -c /tmp/ap.conf; wpa_supplicant -B -i wlan2 -c /tmp/ap2.conf'
```

wlan0 then sees a protected network and an open one. Add a DHCP server on wlan1 (systemd-networkd) if the connection has to get an address.
