#!/usr/bin/env python3
"""The mouse wheel in the desktop's list (#69; docs/design/WHEEL.md), in VICE
with port 1's lines set by the test: a folder of 40 files on drive B. A click
down: the rows one further, the cursor where it was; back up: the picture as
before; at the top it stays; the icon view a row of cells; two panes: only the
one in use; with a menu open nothing moves.
Usage: tests/desktop/d68.py
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "gush"))
from gushvice import Gush, KEY_STUB, OUT  # noqa: E402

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

    def call(routine, a):
        """A core routine of the desktop once from MainLoop."""
        tick = k["ClockTick"]
        v.mem_set(KEY_STUB, bytes([0xA9, tick & 0xFF, 0x8D, 0x9B, 0x84, 0xA9, tick >> 8, 0x8D, 0x9C, 0x84,
                                   0xA9, a, 0x4C, routine & 0xFF, routine >> 8]))
        v.mem_set(0x849B, bytes([KEY_STUB & 0xFF, KEY_STUB >> 8]))
        v.resume()
        time.sleep(5)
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
        call(k["View"], 1)                              # the icon view: a row of cells
        step, first = v.mem_get(k["step"], k["step"])[0], state()
        before = picture()
        wheel(DOWN)
        check("icon view: a row of cells on, the cursor as it was", (step > 1, state()), (True, (first[0] + step, first[1])))
        g.png("desktop-d68-icons")
        wheel(UP)
        check("and back: the picture as before", (state(), picture() == before), (first, True))
        call(k["View"], 0)
        g.keys([0x80 | ord("p")], settle=1)             # two panes: the one in use
        time.sleep(4)
        v.ping()
        check("two panes", v.mem_get(k["panes"], k["panes"])[0] > 0, True)
        first, before = state(), picture()
        wheel(DOWN)
        after = picture()
        halves = [[b"".join(p[r * 232 + x:r * 232 + x + 112] for r in range(17)) for x in (0, 120)]
                  for p in (before, after)]
        g.png("desktop-d68-panes")
        check("two panes: a row on in one, the other as it was",
              (state()[0], sum(a != b for a, b in zip(*halves))), (first[0] + 1, 1))
        wheel(UP)
        check("and back", (state(), picture() == before), (first, True))
        g.keys([0x80 | ord("p")], settle=1)
        time.sleep(4)
        v.ping()
        first = state()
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
