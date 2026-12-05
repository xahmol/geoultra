#!/usr/bin/env python3
"""The hourglass while a folder is read, sorted and drawn (issue #20: a
drive's list at 1 MHz showed nothing busy). ListRead's hourglass stays
until SortNow, from MainLoop, has sorted and drawn the list (icons.s
IdleKeep), and shows through msePicPtr, so the kernal's MainLoop (irq.s
PtrPic, issue #15) keeps it in sprite 0 in between. In VICE, with
GeoUltra's desktop: "/" opened by keys (HOME, RETURN), a checkpoint at
SortNow's start: msePicPtr at the hourglass and sprite 0 the hourglass;
afterwards the pointer (mousePicData) back and nothing busy.
Usage: tests/desktop/d48.py
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "gush"))
sys.path.insert(0, os.path.join(ROOT, "tools", "dev", "harness"))
from gushvice import Gush  # noqa: E402
from vicemon import RESP_CHECKPOINT  # noqa: E402

KEY_HOME, CR = 18, 13
KEY_STUB = 0xC0A0                # (Gush.keys's stub)
SPRITE_PICS = 0x8A00
MOUSE_PIC = 0x84C1


def main():
    k = {}
    for line in open(os.path.join(ROOT, "build", "desktop", "desktop.lbl")):
        p = line.split()
        k.setdefault(p[2].lstrip("."), int(p[1], 16))
    g = Gush("desktop-d48", 6795)
    check, v = g.check, g.v

    def ptr():
        b = v.mem_get(0x31, 0x32)
        return b[0] | b[1] << 8

    try:
        check("the desktop started", g.runsys("GeoUltra Desktop", wait=6), None)
        glass = bytes(v.mem_get(k["Hourglass"], k["Hourglass"] + 62))
        g.keys([KEY_HOME], settle=1)
        old = v.mem_get(0x849B, 0x849C)                 # RETURN as Gush.keys
        v.mem_set(KEY_STUB, bytes([0xA9, CR, 0x8D, 0x04, 0x85,     # sends it, but
                                   0xA9, old[0], 0x8D, 0x9B, 0x84,  # with the
                                   0xA9, old[1], 0x8D, 0x9C, 0x84,  # checkpoint set
                                   0x6C, 0xA3, 0x84]))              # first
        v.mem_set(0x849B, bytes([KEY_STUB & 0xFF, KEY_STUB >> 8]))
        cid = v.checkpoint(k["SortNow"], temporary=True)
        v.resume()
        try:
            v.wait_event(RESP_CHECKPOINT, timeout=60)
            hit = True
        except Exception:
            v.ping()
            v.delete_checkpoint(cid)
            hit = False
        check("a list read, SortNow from MainLoop", hit, True)
        if hit:
            check("in between: msePicPtr at the hourglass", ptr(), k["Hourglass"])
            check("and sprite 0 the hourglass (MainLoop kept it)",
                  bytes(v.mem_get(SPRITE_PICS, SPRITE_PICS + 62)), glass)
        v.resume()
        time.sleep(4)
        v.ping()
        check("drawn: msePicPtr back at mousePicData", ptr(), MOUSE_PIC)
        check("nothing busy", v.mem_get(k["busyDepth"], k["busyDepth"])[0], 0)
        check("sprite 0 the pointer again", bytes(v.mem_get(SPRITE_PICS, SPRITE_PICS + 62)),
              bytes(v.mem_get(MOUSE_PIC, MOUSE_PIC + 62)))
        g.png("desktop-d48")
    finally:
        g.stop()
    sys.exit(0 if g.ok else 1)


if __name__ == "__main__":
    main()
