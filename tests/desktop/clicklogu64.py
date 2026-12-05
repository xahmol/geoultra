#!/usr/bin/env python3
"""A hand test on the U64 (issue #17): logs what a click does while a
person uses the mouse, without booting or changing anything (it only
reads memory through the Ultimate's REST interface). Start GeoUltra and
the program by hand, run this, then click. Every change is printed with
its time: the pointer (mouseXPos/YPos), the left button as GEOS sees it
(mouseData $8505, bit 7 set: released), pressFlag ($39: MOUSE_BIT $20 a
button change not yet taken by MainLoop), mouseOn ($30: bit 7 the mouse,
bit 6 menus, bit 5 icons), faultData ($84B6), mouseVector,
otherPressVec and appMain.
A click that "does not register" shows as: mouseData does not change (the
driver did not see it), or pressFlag keeps MOUSE_BIT (MainLoop did not
take it), or mouseOn without icons (bit 5) when the box is up.
Usage: tests/desktop/clicklogu64.py [SECONDS]   (default 120)
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "engine"))
from feu64 import U64  # noqa: E402


def main():
    seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    u = U64()
    print("Logging for %d seconds: click now." % seconds, flush=True)
    last = None
    start = time.time()
    while time.time() - start < seconds:
        zp = u.read(0x30, 13)                   # mouseOn ... mouseYPos
        vec = u.read(0x849B, 0x14)              # appMain ... otherPressVec
        st = (zp[0], zp[9], zp[10] | zp[11] << 8, zp[12], u.read(0x8505, 1)[0],
              u.read(0x84B6, 1)[0], vec[0] | vec[1] << 8, vec[6] | vec[7] << 8,
              vec[14] | vec[15] << 8)
        if st != last:
            print("%6.1f s  mouseOn $%02X  pressFlag $%02X  pointer %3d,%3d  mouseData $%02X"
                  "  faultData $%02X  appMain $%04X  mouseVector $%04X  otherPressVec $%04X"
                  % ((time.time() - start,) + st), flush=True)
            last = st
    sys.exit(0)


if __name__ == "__main__":
    main()
