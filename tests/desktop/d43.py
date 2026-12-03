#!/usr/bin/env python3
"""The 1351 driver at the screen's top and bottom (issue #4: a fast move
down from near the bottom put the pointer at the top, a fast move up from
near the top at the bottom). In VICE, with GeoUltra's desktop running: no
mouse is on the port, so the pot values stay the same; the driver's
previous Y value (oldY) is set so that the next interrupt computes a move
of 31 (the most Delta gives), down or up, from a set mouseYPos:
- down from y 197: the pointer at the bottom limit (8 bits gave 228, which
  the kernal reads as above line 0);
- up from y 1: at the top limit (8 bits gave 226: past the bottom);
- up 10 from y 100: y 90 (an ordinary move).
Usage: tests/desktop/d43.py
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "gush"))
from gushvice import Gush  # noqa: E402

OLD_Y = 0xFE8A          # the 1351 driver's oldY (src/input/mouse1351.s: after
                        # its three jumps, oldX at $FE89)
MOUSE_Y = 0x3C
MOUSE_TOP, MOUSE_BOTTOM = 0x84B8, 0x84B9


def main():
    g = Gush("desktop-d43", 6697)
    check = g.check
    v = g.v
    try:
        check("the desktop started", g.runsys("GeoUltra Desktop", wait=6), None)
        top, bottom = v.mem_get(MOUSE_TOP, MOUSE_BOTTOM)
        pot = v.mem_get(OLD_Y, OLD_Y)[0]                # (the pot's value now)

        def move(y, steps):
            """mouseYPos = y, oldY so that the next update moves STEPS (+ up)."""
            v.mem_set(MOUSE_Y, bytes([y]))
            v.mem_set(OLD_Y, bytes([(pot - 2 * steps) & 0xFF]))
            v.resume()
            time.sleep(0.3)
            v.ping()
            return v.mem_get(MOUSE_Y, MOUSE_Y)[0]
        check("down 31 from y 197: at the bottom", move(197, -31), bottom)
        check("up 31 from y 1: at the top", move(1, 31), top)
        check("up 10 from y 100: y 90", move(100, 10), 90)
    finally:
        g.stop()
    sys.exit(0 if g.ok else 1)


if __name__ == "__main__":
    main()
