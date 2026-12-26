#!/usr/bin/env python3
"""The task list with many tasks (task.s, module 97 Items and Draw): made-up
slots in the table (REU bank 1, TABLE), the list opened and closed with
RUN/STOP, no task switched. 6 and 7 tasks: new and close; 8: close only (no
slot is free, and the box has nine rows). Nothing is drawn below the box, and
the desktop is back afterwards.
Screens: build/harness/gush/desktop-d67-N.png.
Usage: tests/desktop/d67.py
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "gush"))
from gushvice import Gush, OUT, KEY_STUB  # noqa: E402

KEY_STOP, STASH = 22, 0x90
TABLE, TBL_LEN, TASKS_MAX = 0x1E00, 16, 8           # (task.s)
P_COUNT, P_ITEMS = 0x9FF0, 0x9FF5
NEW, CLOSE = 0x80, 0x81
BOX = (80, 39, 240, 151)                            # (BOX_CARD ... BOX_ROWS; the picture is a line higher)
BUF = 0x7F40


def labels(*path):
    out = {}
    for line in open(os.path.join(ROOT, "build", *path)):
        p = line.split()
        out.setdefault(p[2].lstrip("."), int(p[1], 16))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    k, kern = labels("desktop", "desktop.lbl"), labels(os.environ.get("GEOULTRA_KERNAL", "kernal64") + ".lbl")
    g = Gush("desktop-d67", 6867, [])
    v = g.v

    def settle(s):
        time.sleep(s)
        v.ping()

    def stash(addr, data):
        """DATA to REU bank 1, by a call from MainLoop."""
        ram, tick = kern["SysRAMOp"], k["ClockTick"]
        v.mem_set(BUF, data)
        v.mem_set(KEY_STUB, bytes([0xA9, tick & 255, 0x8D, 0x9B, 0x84, 0xA9, tick >> 8, 0x8D, 0x9C, 0x84,
                                   0xA9, BUF & 255, 0x85, 2, 0xA9, BUF >> 8, 0x85, 3, 0xA9, addr & 255, 0x85, 4,
                                   0xA9, addr >> 8, 0x85, 5, 0xA9, len(data), 0x85, 6, 0xA9, 0, 0x85, 7,
                                   0xA9, 1, 0x85, 8, 0xA0, STASH, 0x4C, ram & 255, ram >> 8]))
        v.mem_set(0x849B, bytes([KEY_STUB & 255, KEY_STUB >> 8]))
        v.resume()
        settle(2)

    def dots():
        w, _, pix = v.screen_pixels()
        return [bytes(pix[y * w:y * w + 320]) for y in range(200)]

    def outside(rows):
        return [r[:BOX[0]] + r[BOX[2]:] if BOX[1] <= y < BOX[3] else r for y, r in enumerate(rows)][16:]

    def still():
        """The screen once it is the same three times (the clock's line left out)."""
        seen = [dots()]
        for _ in range(40):
            v.resume()
            settle(1)
            seen.append(dots())
            if len(seen) > 2 and seen[-1][16:] == seen[-2][16:] == seen[-3][16:]:
                break
        return seen[-1]

    before = still()
    for n in (6, 7, 8):
        for i in range(1, TASKS_MAX):               # (slot 0: the desktop itself)
            name = b"PROGRAM %d" % (i + 1) if i < n else b""
            stash(TABLE + i * TBL_LEN, (bytes([i < n]) + name).ljust(TBL_LEN, b"\0"))
        v.mem_set(kern["taskReq"], b"\x80")
        v.resume()
        settle(3)
        count = v.mem_get(P_COUNT, P_COUNT)[0]
        items = list(v.mem_get(P_ITEMS, P_ITEMS + 9))[:count]
        g.check("%d tasks: the list" % n, items, list(range(n)) + ([NEW] if n < TASKS_MAX else []) + [CLOSE])
        now = dots()
        g.check("%d tasks: lines with a change beside the box" % n,
                [y + 16 for y, (a, b) in enumerate(zip(outside(now), outside(before))) if a != b], [])
        g.check("%d tasks: the box's lower edge whole" % n, len(set(now[BOX[3] - 1][BOX[0]:BOX[2]])), 1)
        v.display(os.path.join(OUT, "desktop-d67-%d.png" % n))
        head = v.mem_get(kern["qHead"], kern["qHead"])[0]
        v.mem_set(kern["keyQueue"] + head, bytes([KEY_STOP]))
        v.mem_set(kern["qHead"], bytes([(head + 1) & 15]))
        v.mem_set(0x39, bytes([v.mem_get(0x39, 0x39)[0] | 0x80]))
        v.resume()
        settle(2)
        g.check("%d tasks: closed: the desktop as before" % n, dots()[16:] == before[16:], True)
    g.stop()
    sys.exit(0 if g.ok else 1)


if __name__ == "__main__":
    main()
