#!/usr/bin/env python3
"""GeoUltra's desktop at 1 MHz (issues #7 and #12). In VICE, on drive B
(gush and three plain files): a click on a row, then a click on another
row, with breakpoints on ListDraw and DrawRow: no whole list is drawn,
only the rows whose look changed (at most two per click: the old and the
new); VICE without warp (a real C64's speed, as on an Ultimate II+); a
double click as a person makes it, through the 1351 driver (two clicks
0.23 s apart, the second made while the desktop still draws the first:
the driver holds its release until MainLoop has taken the press; the
double-click count not touched): gush starts. Before the fixes every
click drew the whole list, and at 1 MHz that drawing used up the half
second of the double-click time.
Usage: tests/desktop/d42.py
"""
import os
import socket
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "gush"))
from gushvice import Gush  # noqa: E402
from vicemon import RESP_CHECKPOINT  # noqa: E402


LAST_BTN = 0xFE8E      # the 1351 driver's lastBtn (src/input/mouse1351.s)


def labels():
    out = {}
    for line in open(os.path.join(ROOT, "build", "desktop", "desktop.lbl")):
        p = line.split()
        out.setdefault(p[2].lstrip("."), int(p[1], 16))
    return out


def main():
    k = labels()
    gush = open(os.path.join(ROOT, "build", "gush", "gush.bin"), "rb").read()[:16]
    tmp = tempfile.mkdtemp()
    files = []
    for n in ("zz1", "zz2", "zz3"):                     # (sorted after gush)
        p = os.path.join(tmp, n)
        open(p, "wb").write(b"test\n")
        files.append(p)
    g = Gush("desktop-d42", 6642, files=files, extra=["+warp"])   # (a real C64's speed)
    check = g.check
    v = g.v

    def path():
        return bytes(v.mem_get(k["path"], k["path"] + 15)).split(b"\0")[0].decode("latin1")

    def button(x, y, down):
        if down:
            v.mem_set(0x3A, bytes([x & 0xFF, x >> 8, y]))
        v.mem_set(0x8505, b"\x00" if down else b"\x80")
        pf = v.mem_get(0x39, 0x39)[0]
        v.mem_set(0x39, bytes([pf | 0x20]))

    def press(x, y, wait=2):
        button(x, y, True)
        v.resume()
        time.sleep(0.5)
        v.ping()
        button(x, y, False)
        v.resume()
        time.sleep(wait)
        v.ping()

    def counted_click(x, y):
        """A click with breakpoints on ListDraw and DrawRow: their hits."""
        names = {k["ListDraw"]: "ListDraw", k["DrawRow"]: "DrawRow"}
        cids = [v.checkpoint(a, temporary=False) for a in names]
        hits = {"ListDraw": 0, "DrawRow": 0}
        button(x, y, True)
        v.resume()
        time.sleep(0.4)
        v.ping()
        button(x, y, False)
        v.resume()
        while True:
            try:
                v.wait_event(RESP_CHECKPOINT, timeout=3)
            except (socket.timeout, TimeoutError, OSError):
                break
            name = names.get(v.regs_get()["PC"], "?")
            hits[name] = hits.get(name, 0) + 1
            v.resume()
        v.ping()
        for c in cids:
            v.delete_checkpoint(c)
        return hits

    try:
        check("the desktop started", g.runsys("GeoUltra Desktop", wait=6), None)
        LIST_TOP, ROW_H = (v.mem_get(k[n], k[n])[0] for n in ("listTop", "rowH"))
        n = v.mem_get(k["sideCount"], k["sideCount"])[0]   # B's sidebar line
        codes = bytes(v.mem_get(k["sideLetters"], k["sideLetters"] + n - 1))
        top = v.mem_get(k["sideTops"] + codes.index(b"b"), k["sideTops"] + codes.index(b"b"))[0]
        press(30, top + 4, wait=3)
        check("a click on drive B's line: /b", path(), "/b")

        def row(i):
            return LIST_TOP + ROW_H * i + 4
        h = counted_click(150, row(2))                  # zz1 (after "..", gush)
        check("a click on a row: no whole list drawn (#12)", h["ListDraw"], 0)
        check("a click on a row: at most two rows drawn", h["DrawRow"] <= 2, True)
        h = counted_click(150, row(3))                  # zz2: zz1 off, zz2 on
        check("a click on another row: no whole list drawn", h["ListDraw"], 0)
        check("a click on another row: the two rows drawn", h["DrawRow"], 2)

        x, y = 150, row(1)                              # gush
        check("the 1351 driver's lastBtn: released", v.mem_get(LAST_BTN, LAST_BTN)[0], 0x80)
        v.mem_set(0x3A, bytes([x & 0xFF, x >> 8, y]))
        for second in (False, True):                    # two clicks, 0.23 s apart
            v.mem_set(LAST_BTN, b"\x00")                 # a press as the driver
            v.mem_set(0x8505, b"\x00")                   # took it from the port;
            v.mem_set(0x39, bytes([v.mem_get(0x39, 0x39)[0] | 0x20]))   # the port
            v.resume()                                  # (up in VICE) is the
            time.sleep(20 if second else 0.23)          # release, through the
            v.ping()                                    # driver
        check("a double click at 1 MHz, count not touched: gush runs (#7)",
              bytes(v.mem_get(0x0400, 0x040F)), gush)
    finally:
        g.stop()
    sys.exit(0 if g.ok else 1)


if __name__ == "__main__":
    main()
