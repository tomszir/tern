#!/usr/bin/env python3
"""Drives the headless test tablet over QMP: screenshots, keys, clicks, touch.

    python3 tests/vm.py ACTION [ARG] [ACTION [ARG]...]

Actions run in order:
    shot NAME          save a screenshot as NAME.png in the VM folder and print its path
    key COMBO          press keys together, as QEMU qcodes joined by "+" (ctrl+alt+t)
    type TEXT          type text on a US keyboard
    sleep SECONDS      wait
    click X,Y          left click at a point on the 1360x768 screen
    rclick X,Y         right click
    move X,Y           move the pointer
    swipe X,Y>X,Y      drag one finger from one point to the other
    swipe3 X,Y>X,Y     the same with three fingers side by side
    qmp COMMAND        run a QMP command without arguments and print its answer as JSON
    quit               stop the VM

The VM folder (qmp.sock lives there) is $TERN_VM_DIR, or cache/vm in the repo when that is not set.
Unix socket paths longer than 107 bytes fail, so deep checkouts need a shorter TERN_VM_DIR.
"""

import json
import os
import pathlib
import socket
import sys
import time

VM_DIR = pathlib.Path(os.environ.get("TERN_VM_DIR") or pathlib.Path(__file__).resolve().parent.parent / "cache/vm")
W, H = 1360, 768


class Qmp:
    """A QMP connection. Call it with a command and its arguments to get the answer."""

    def __init__(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.connect(str(VM_DIR / "qmp.sock"))
        self.file = self.sock.makefile("rw")
        self.file.readline()  # the greeting
        self("qmp_capabilities")

    def __call__(self, cmd, **arguments):
        self.file.write(json.dumps({"execute": cmd, "arguments": arguments}) + "\n")
        self.file.flush()
        while True:  # skip events until the answer comes
            reply = json.loads(self.file.readline())
            if "return" in reply:
                return reply["return"]
            if "error" in reply:
                raise SystemExit(reply["error"]["desc"])


# Characters typed with shift, and the key under them.
SHIFTED = {
    "!": "1",
    "@": "2",
    "#": "3",
    "$": "4",
    "%": "5",
    "^": "6",
    "&": "7",
    "*": "8",
    "(": "9",
    ")": "0",
    "_": "minus",
    "+": "equal",
    "{": "bracket_left",
    "}": "bracket_right",
    "|": "backslash",
    ":": "semicolon",
    '"': "apostrophe",
    "<": "comma",
    ">": "dot",
    "?": "slash",
    "~": "grave_accent",
}
# Characters whose key is not named after them.
PLAIN = {
    " ": "spc",
    "-": "minus",
    "=": "equal",
    "[": "bracket_left",
    "]": "bracket_right",
    "\\": "backslash",
    ";": "semicolon",
    "'": "apostrophe",
    ",": "comma",
    ".": "dot",
    "/": "slash",
    "`": "grave_accent",
    "\n": "ret",
}


def combo(qmp, keys, hold=60):
    """Press keys together for hold milliseconds."""
    qmp("send-key", keys=[{"type": "qcode", "data": key} for key in keys], **{"hold-time": hold})
    time.sleep(hold / 1000 + 0.03)


def type_text(qmp, text):
    for char in text:
        if char in SHIFTED:
            combo(qmp, ["shift", SHIFTED[char]], 25)
        elif char.isupper():
            combo(qmp, ["shift", char.lower()], 25)
        else:
            combo(qmp, [PLAIN.get(char, char)], 25)


def absolute(value, size):
    """A screen coordinate on QEMU's 0 to 32767 absolute scale."""
    return int(value / size * 32767)


def move(qmp, x, y):
    qmp(
        "input-send-event",
        events=[
            {"type": "abs", "data": {"axis": "x", "value": absolute(x, W)}},
            {"type": "abs", "data": {"axis": "y", "value": absolute(y, H)}},
        ],
    )


def click(qmp, x, y, button="left"):
    move(qmp, x, y)
    time.sleep(0.15)
    for down in (True, False):
        qmp("input-send-event", events=[{"type": "btn", "data": {"button": button, "down": down}}])
        time.sleep(0.06)


def shot(qmp, name):
    """Save a screenshot in the VM folder and return its path."""
    path = VM_DIR / f"{name}.png"
    qmp("screendump", filename=str(path), format="png")
    return path


def touch(qmp, points, steps=14, slots=1):
    """Drag from the first point to the second with `slots` fingers, 80 pixels apart."""
    (x0, y0), (x1, y1) = points

    def finger(kind, slot, x, y):
        """The multi-touch events for one finger: begin, update or end."""

        def event(event_type, axis, value):
            tracking_id = 100 + slot if kind != "end" else -1
            data = {"type": event_type, "slot": slot, "tracking-id": tracking_id, "axis": axis, "value": int(value)}
            return {"type": "mtt", "data": data}

        position = [event("data", "x", x / W * 32767), event("data", "y", y / H * 32767)] if kind != "end" else []
        return [event(kind, "x", 0), *position]

    for step in range(steps + 1):
        kind = "update" if step else "begin"
        x = x0 + (x1 - x0) * step / steps
        y = y0 + (y1 - y0) * step / steps
        qmp("input-send-event", events=[e for slot in range(slots) for e in finger(kind, slot, x + slot * 80, y)])
        time.sleep(0.012)
    qmp("input-send-event", events=[e for slot in range(slots) for e in finger("end", slot, 0, 0)])


def point(text):
    """Parse "X,Y" into two numbers."""
    return tuple(map(float, text.split(",")))


def main(args):
    qmp = Qmp()
    while args:
        action = args.pop(0)
        if action == "shot":
            print(shot(qmp, args.pop(0)))
        elif action == "key":
            combo(qmp, args.pop(0).split("+"))
        elif action == "type":
            type_text(qmp, args.pop(0))
        elif action == "sleep":
            time.sleep(float(args.pop(0)))
        elif action in ("click", "rclick"):
            x, y = point(args.pop(0))
            click(qmp, x, y, "left" if action == "click" else "right")
        elif action == "move":
            move(qmp, *point(args.pop(0)))
        elif action == "swipe":
            touch(qmp, [point(p) for p in args.pop(0).split(">")])
        elif action == "swipe3":
            touch(qmp, [point(p) for p in args.pop(0).split(">")], slots=3)
        elif action == "qmp":
            print(json.dumps(qmp(args.pop(0))))
        elif action == "quit":
            qmp("quit")


if __name__ == "__main__":
    main(sys.argv[1:])
