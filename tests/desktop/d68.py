#!/usr/bin/env python3
"""The mouse wheel in the desktop's list (#69; docs/design/WHEEL.md), in VICE
with port 1's lines set by the test: a folder of 40 files on drive B. A click
down: the rows one further, the cursor where it was; back up: the picture as
before; at the top it stays; with a menu open nothing moves.
Usage: tests/desktop/d68.py
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "gush"))
from gushvice import Gush, OUT  # noqa: E402

KEY_DOWN, CR = 17, 13
UP, DOWN = 0x04, 0x08
MENU_NUMBER, MOUSE2 = 0x84B7, 0xC0E6


def main():
    k = {}
    for line in open(os.path.join(ROOT, "build", "desktop", "desktop.lbl")):
        p = line.split()
        k.setdefault(p[2].lstrip("."), int(p[1], 16))
    src = os.path.join(OUT, "d68-files")
    os.makedirs(src, exist_ok=True)
    files = []
    for i in range(40):
        files.append(os.path.join(src, "w%02d" % i))
        open(files[-1], "w").write("x\n")
    g = Gush("desktop-d68", 6868, [f + ",s" for f in files], extra=["-controlport1device", "37"])
    v, check = g.v, g.check

    def wheel(line, n=1):
        for _ in range(n):
            for value in (0xFF - line, 0xFF):
                v.joyport_set(0, value)
                v.resume()
                time.sleep(0.7)
                v.ping()

    def state():
        return tuple(int.from_bytes(bytes(v.mem_get(k[n], k[n] + 1)), "little") for n in ("top", "cur"))

    def picture():
        """The list's part of the bitmap, below the path line."""
        return b"".join(bytes(v.mem_get(0xA000 + r * 320 + 11 * 8, 0xA000 + r * 320 + 319)) for r in range(6, 23))

    def press(x, y):
        for button in (0x00, 0x80):
            v.mem_set(0x3A, bytes([x & 0xFF, x >> 8, y]))
            v.mem_set(0x8505, bytes([button]))
            v.mem_set(0x39, bytes([v.mem_get(0x39, 0x39)[0] | 0x20]))
            v.resume()
            time.sleep(1)
            v.ping()
            if not button:
                yield

    try:
        v.joyport_set(0, 0xFF)
        check("the desktop started", g.runsys("GeoUltra Desktop", wait=6), None)
        g.keys([KEY_DOWN, CR], settle=0.5)
        time.sleep(4)
        v.ping()
        check("in /b, 40 files or more", (bytes(v.mem_get(k["path"], k["path"] + 2)),
                                         v.mem_get(k["count"], k["count"])[0] >= 40), (b"/b\0", True))
        first, before = state(), picture()
        wheel(DOWN)
        check("a click down: a row on, the cursor as it was", state(), (first[0] + 1, first[1]))
        check("the rows drawn anew", picture() != before, True)
        wheel(DOWN, 2)
        check("two more", state()[0], first[0] + 3)
        g.png("desktop-d68")
        wheel(UP, 3)
        check("back up: the picture as before", (state(), picture() == before), (first, True))
        wheel(UP)
        check("at the top: stays, no click left over", (state(), v.mem_get(MOUSE2, MOUSE2)[0] & 0x0C), (first, 0))
        held = press(10, 6)                             # geos
        next(held)
        check("a menu open", v.mem_get(MENU_NUMBER, MENU_NUMBER)[0] > 0, True)
        wheel(DOWN)
        check("nothing moves under it", state(), first)
    finally:
        g.stop()
    print("d68: all passed" if g.ok else "d68: FAILED")
    sys.exit(0 if g.ok else 1)


if __name__ == "__main__":
    main()
