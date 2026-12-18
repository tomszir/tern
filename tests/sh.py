#!/usr/bin/env python3
"""Run a root command inside the headless test tablet. --user runs it in the desktop session.

    python3 tests/sh.py [--user] COMMAND...

The words of COMMAND are joined with spaces and run by the root shell on the VM's serial console;
its output (stdout and stderr) is printed. --user runs it as the first logged-in user, with that
session's Sway, Wayland and D-Bus environment. Gives up waiting after 90 seconds of silence.

The VM folder (serial.sock lives there) is $TERN_VM_DIR, or cache/vm in the repo when that is not set.
Unix socket paths longer than 107 bytes fail, so deep checkouts need a shorter TERN_VM_DIR.
"""

import os
import pathlib
import shlex
import socket
import sys
import time
import uuid

VM_DIR = pathlib.Path(os.environ.get("TERN_VM_DIR") or pathlib.Path(__file__).resolve().parent.parent / "cache/vm")

# Finds the first desktop session's user, then runs the command as them with the session's environment.
AS_USER = (
    "U=$(loginctl list-sessions --no-legend|awk '$2>=1000{print $3;exit}'); I=$(id -u $U); "
    "S=$(ls /run/user/$I/sway-ipc.*.sock|head -1); W=$(basename $(ls /run/user/$I/wayland-?|head -1)); "
    "runuser -u $U -- env HOME=/home/$U XDG_RUNTIME_DIR=/run/user/$I SWAYSOCK=$S WAYLAND_DISPLAY=$W "
    "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$I/bus XDG_CURRENT_DESKTOP=sway bash -c "
)


def main(args):
    as_user = args[0] == "--user" and args.pop(0)
    cmd = " ".join(args)
    if as_user:
        cmd = AS_USER + shlex.quote(cmd)

    # The output is framed by two markers, so the console's echo and prompts can be cut away.
    marker = uuid.uuid4().hex[:8]
    sock = socket.socket(socket.AF_UNIX)
    sock.connect(str(VM_DIR / "serial.sock"))
    sock.settimeout(90)
    sock.sendall(b"stty -echo cols 400 2>/dev/null\n")
    time.sleep(0.4)
    sock.sendall(f"echo {marker}A; {{ {cmd} ; }} 2>&1; echo {marker}Z$?\n".encode())
    received = ""
    try:
        while f"\n{marker}Z" not in received:
            received += sock.recv(65536).decode(errors="replace").replace("\r", "")
    except TimeoutError:
        pass
    start = received.find(f"\n{marker}A\n")
    if start >= 0:
        print(received[start + 10 :].split(f"\n{marker}Z")[0].split(f"{marker}Z")[0])
    else:
        print(received)


if __name__ == "__main__":
    main(sys.argv[1:])
