#!/usr/bin/env python3
"""GeoUltra's desktop in VICE: two panes' drive letters (listin.s,
overlay 8; the user's decision 2026-11-13). With two panes on, each
path line ends in the letters of the drives with an image and E, drawn
from ClockTick (lettersDue); a click on B in the active pane opens /b
there, the other pane keeps its folder; a click on the path text opens
the places' list (drives, roots, favourites), its "drive A" opens /a.
Screens:
build/harness/gush/desktop-d17*.png.
Usage: tests/desktop/d17.py
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "gush"))
from gushvice import Gush, OUT, harness, KEY_STUB  # noqa: E402
from vicemon import RESP_CHECKPOINT  # noqa: E402

KEY_DOWN, KEY_HOME = 17, 18
VIEW_LIST, VIEW_ICONS = 0, 1
CELL_W, CELL_H, STRIP_LEFT = 40, 32, 312


def main():
    os.makedirs(OUT, exist_ok=True)
    files = []
    for i in range(30):
        path = os.path.join(OUT, "i%02d" % i)
        open(path, "wb").write(b"file %d\r" % i)
        files.append(path)
    k, kern = {}, {}
    for line in open(os.path.join(ROOT, "build", "desktop", "desktop.lbl")):
        p = line.split()
        k.setdefault(p[2].lstrip("."), int(p[1], 16))
    for line in open(os.path.join(ROOT, "build", os.environ.get("GEOULTRA_KERNAL", "kernal64") + ".lbl")):
        p = line.split()
        kern.setdefault(p[2].lstrip("."), int(p[1], 16))
    files = []
    for name in ("f1", "f2"):
        path = os.path.join(OUT, name)
        open(path, "wb").write(b"pane %s\r" % name.encode())
        files.append(path)
    g = Gush("desktop-d17", 6717, files)
    check = g.check
    v = g.v

    def byte(name):
        return v.mem_get(k[name], k[name])[0]

    def word(name):
        return int.from_bytes(bytes(v.mem_get(k[name], k[name] + 1)), "little")

    def settle(s=3):
        time.sleep(s)
        v.ping()

    def call(routine, a, s=6):
        tick = k["ClockTick"]
        v.mem_set(KEY_STUB, bytes([0xA9, tick & 0xFF, 0x8D, 0x9B, 0x84, 0xA9, tick >> 8, 0x8D, 0x9C,
                                   0x84, 0xA9, a, 0x4C, routine & 0xFF, routine >> 8]))
        v.mem_set(0x849B, bytes([KEY_STUB & 0xFF, KEY_STUB >> 8]))
        v.resume()
        settle(s)

    def press(x, y, s=4):
        v.mem_set(0x3A, bytes([x & 0xFF, x >> 8, y]))
        v.mem_set(0x8505, b"\x00")
        pf = v.mem_get(0x39, 0x39)[0]
        v.mem_set(0x39, bytes([pf | 0x20]))
        v.resume()
        for _ in range(60):                     # (the press taken before
            time.sleep(0.25)                    # the pause: a slow long
            v.ping()                            # run, #37)
            if not v.mem_get(0x39, 0x39)[0] & 0x20:
                break
            v.resume()
        v.resume()
        settle(s)

    def cells():
        """The colours of the cells wholly below the places' list: 3 items, 100 pixels wide."""
        first, out = (byte("pathY") + 2 + 7) // 8, b""
        for y in range(first, (byte("pathY") + 2 + 3 * 12) // 8):
            out += bytes(v.mem_get(0x8C00 + 40 * y, 0x8C00 + 40 * y + 11))
        return out

    def bottom_line():
        """Lines from the list's top to the next one that is set all along."""
        top = byte("pathY") + 2
        for y in range(top + 3, top + 90):
            row = 0xA000 + (y >> 3) * 320 + (y & 7)
            if all(v.mem_get(row + 8 * c, row + 8 * c)[0] == 0xFF for c in range(1, 12)):
                return y - top
        return None

    def here():
        return bytes(v.mem_get(k["path"], k["path"] + 15)).split(b"\0")[0].decode("latin1")
    try:
        fe = kern["ExtTable"] + 30                          # FE_CD /b, the desktop
        start = harness.TRAMPOLINE
        nm, desk = 0x4F00, 0x4F10
        code = [0x78, 0xA9, 0x30, 0x85, 0x01,
                0xA9, nm & 0xFF, 0x85, 0x02, 0xA9, nm >> 8, 0x85, 0x03,
                0xA9, 11, 0x20, fe & 0xFF, fe >> 8,
                0xA9, desk & 0xFF, 0x85, 0x02, 0xA9, desk >> 8, 0x85, 0x03,
                0xA9, 22, 0x20, fe & 0xFF, fe >> 8]
        end = start + len(code)
        code += [0x4C, end & 0xFF, end >> 8]
        v.resume()
        settle(5)
        jt = v.mem_get(0xC1C3, 0xC1C5)
        cid = v.checkpoint(jt[1] | jt[2] << 8, temporary=False)
        v.resume()
        v.wait_event(RESP_CHECKPOINT)
        v.delete_checkpoint(cid)
        v.mem_set(start, bytes(code))
        v.mem_set(nm, b"/b\0")
        v.mem_set(desk, b"GeoUltra Desktop\0")
        v.regs_set({"PC": start})
        v.resume()
        settle(8)
        call(k["Drive"], ord("a"))
        call(k["View"], VIEW_ICONS)
        call(k["TwoPanes"], 0, s=8)
        settle(3)
        g.png("desktop-d17")
        check("two panes: the letters drawn (the flag cleared)", byte("lettersDue"), 0)
        press(158 - 2 * 9 + 3, byte("pathY") - 3, s=6)      # B in the left pane (A B E packed)
        g.png("desktop-d17-b")
        check("B: the left pane at /b, still the active one", (byte("active"), here()), (0, "/b"))
        call(k["Drive"], ord("a"))                          # (icons of several colours below the list)
        colours = cells()
        check("icons below the list have colours of their own", len(set(colours)) > 1, True)
        press(40, byte("pathY") - 3, s=4)                    # the path text: the places' list
        g.png("desktop-d17-places")
        check("the places' list: all in the list's colour", set(cells()), {byte("cDesk")})
        check("the places' list: its bottom line right below the last item", bottom_line(), 3 * 12 + 1)
        press(40, 190, s=4)                                  # beside it: closed
        check("closed: the icons' colours back", cells(), colours)
        press(40, byte("pathY") - 3, s=4)
        press(40, byte("pathY") + 3 + 0 * 12 + 6, s=6)       # its first item: drive A
        check("the places' list: drive A opened in the pane", here(), "/a")
        v.mem_set(k["favs"], b"/usb0/GEOULTRA/my documents\0")   # a favourite: its last folder's name
        v.mem_set(k["counts"] + 0, b"\x01")                  # (L_FAV)
        press(40, byte("pathY") - 3, s=4)
        g.png("desktop-d17-favourite")
        item = bytes(v.mem_get(k["mtext"] + 3 * 16, k["mtext"] + 3 * 16 + 15)).split(b"\0")[0]
        check("the places' list: a favourite by its folder's name", item, b"my documents")
        press(40, 190, s=4)
        call(k["Drive"], ord("b"))
        v.mem_set(k["cur"], b"\x01\x00")                     # (the first file, not "..")
        call(k["CopyOther"], 0)                             # the other pane shows "/": no place for a file
        g.png("desktop-d17-root")
        said = bytes(v.mem_get(k["textBuf"], k["textBuf"] + 47)).split(b"\0")[0]
        check('a copy into "/": said why not', said, b"Only inside a drive or folder.")
    finally:
        g.stop()
    sys.exit(0 if g.ok else 1)


if __name__ == "__main__":
    main()
