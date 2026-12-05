#!/usr/bin/env python3
"""The safe start's note (issue #24; src/kernal/safe.s, src/desktop/note.s
SafeNote). In VICE no key can be held at the cold start, so the state a
safe start leaves is set up: the kernal's guSafe $C0FE bit 7. StartNote:
the dialog "Safe start (CTRL held):" opens (bit 6 set after it, so that
it is said once).
Screen: build/harness/gush/desktop-d50.png.
Usage: tests/desktop/d50.py
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "gush"))
from gushvice import Gush, KEY_STUB  # noqa: E402

GU_HIB_OLD = 0xC0FD
GU_SAFE = 0xC0FE
APP_MAIN = 0x849B


def main():
    k = {}
    for line in open(os.path.join(ROOT, "build", "desktop", "desktop.lbl")):
        p = line.split()
        k.setdefault(p[2].lstrip("."), int(p[1], 16))
    g = Gush("desktop-d50", 6797)
    check, v = g.check, g.v

    def call(routine, s=4):
        tick = k["ClockTick"]
        v.mem_set(KEY_STUB, bytes([0xA9, tick & 0xFF, 0x8D, 0x9B, 0x84, 0xA9, tick >> 8, 0x8D,
                                   0x9C, 0x84, 0x4C, routine & 0xFF, routine >> 8]))
        v.mem_set(APP_MAIN, bytes([KEY_STUB & 0xFF, KEY_STUB >> 8]))
        v.resume()
        time.sleep(s)
        v.ping()

    try:
        check("the desktop started", g.runsys("GeoUltra Desktop", wait=6), None)
        v.ping()
        v.mem_set(GU_SAFE, b"\x80")
        call(k["StartNote"])
        g.png("desktop-d50")
        box = bytes(v.mem_get(0xA000 + 6 * 320, 0xA000 + 13 * 320 - 1))
        check("a dialog drawn (its text rows not blank)", any(box), True)
        check("guSafe: said (bit 6), still safe (bit 7)", v.mem_get(GU_SAFE, GU_SAFE)[0], 0xC0)
    finally:
        g.stop()
    sys.exit(0 if g.ok else 1)


if __name__ == "__main__":
    main()
