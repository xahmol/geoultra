#!/usr/bin/env python3
"""profile.py - where GeoUltra's time goes at 1 MHz (the speed sweep,
docs/design/DESIGN.md "Code sweeps"). VICE at a real C64's speed (no
warp), drive B with a few files; each scenario repeats a user action and
samples the program counter through the binary monitor while the action
runs. A sample is resolved to the routine it is in: the kernal (its
overlay module by ovCur), the desktop (its overlay by curOvl), so code
that shares an address in different overlays is told apart. Prints per
scenario the time an action takes (in frames, from the interrupt's
dblClickCount where the action sets it) and the routines by share of
the samples.

    tools/dev/profile.py [scenario ...] [--reps N]

Scenarios: click (a click on a list row: from the release until the
double-click time starts, issue #7/#12).
"""
import argparse
import bisect
import collections
import os
import re
import socket
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests", "gush"))
from gushvice import Gush  # noqa: E402

DBL_CLICK = 0x8515
OVL_LO, OVL_HI = 0x9D80, 0x9F70             # the kernal's overlay module area
DOVL_LO, DOVL_HI = 0x5000, 0x6000           # the desktop's overlays


def read_labels(path):
    """name -> address, from an ld65 -Ln file."""
    out = {}
    for line in open(path):
        p = line.split()
        if len(p) >= 3:
            out.setdefault(p[2].lstrip("."), int(p[1], 16))
    return out


def read_modules(path):
    """segment -> [object files] from an ld65 map's modules list."""
    seg = collections.defaultdict(list)
    obj = None
    for line in open(path):
        if line.startswith("Segment list"):
            break
        m = re.match(r"^(\S+\.o):", line)
        if m:
            obj = m.group(1)
            continue
        m = re.match(r"^\s+(\S+)\s+Offs=", line)
        if m and obj:
            seg[m.group(1)].append(obj)
    return seg


def source_labels(src):
    """The global labels a source defines (Name: or Name = *)."""
    names = set()
    try:
        for line in open(src, encoding="latin1"):
            m = re.match(r"^([A-Za-z_]\w*):", line) or re.match(r"^([A-Za-z_]\w*)\s*=\s*\*", line)
            if m:
                names.add(m.group(1))
    except OSError:
        pass
    return names


class Resolver:
    """A program counter (with the loaded overlays) -> 'part:Routine'."""

    def __init__(self):
        self.k = read_labels(os.path.join(ROOT, "build", "kernal64.lbl"))
        self.d = read_labels(os.path.join(ROOT, "build", "desktop", "desktop.lbl"))
        kseg = read_modules(os.path.join(ROOT, "build", "kernal64.map"))
        dseg = read_modules(os.path.join(ROOT, "build", "desktop", "desktop.map"))
        self.kmod = {}                      # module number -> sorted [(addr, name)]
        for s, objs in kseg.items():
            m = re.match(r"^OVL(\d+)$", s)
            if m:
                self.kmod[int(m.group(1))] = self._table(self.k, objs, "src/kernal", OVL_LO, OVL_HI)
        self.dovl = {}
        for s, objs in dseg.items():
            m = re.match(r"^OV(\d+)$", s)
            if m:
                self.dovl[int(m.group(1))] = self._table(self.d, objs, "src/desktop", DOVL_LO, DOVL_HI)
        self.kres = sorted((a, n) for n, a in self.k.items()
                           if not n.startswith("@") and a >= 0x8000 and not OVL_LO <= a < OVL_HI)
        self.dres = sorted((a, n) for n, a in self.d.items()
                           if not n.startswith("@") and 0x0400 <= a < DOVL_LO)

    @staticmethod
    def _table(labels, objs, srcdir, lo, hi):
        names = set()
        for o in objs:
            names |= source_labels(os.path.join(ROOT, srcdir, o[:-2] + ".s"))
        return sorted((labels[n], n) for n in names if n in labels and lo <= labels[n] < hi)

    @staticmethod
    def _near(table, pc, tag):
        i = bisect.bisect_right([a for a, _ in table], pc) - 1
        return "%s:%s" % (tag, table[i][1]) if i >= 0 else "%s:$%04X" % (tag, pc)

    def name(self, pc, kmod, dovl):
        if OVL_LO <= pc < OVL_HI:
            return self._near(self.kmod.get(kmod, []), pc, "k%d" % kmod)
        if pc >= 0x8000:
            return self._near(self.kres, pc, "k")
        if DOVL_LO <= pc < DOVL_HI:
            return self._near(self.dovl.get(dovl, []), pc, "d%d" % dovl)
        return self._near(self.dres, pc, "d")


class Session:
    """GeoUltra's desktop in VICE at real speed, on drive B."""

    def __init__(self, port=6650):
        tmp = tempfile.mkdtemp()
        files = []
        for n in ("zz1", "zz2", "zz3"):
            p = os.path.join(tmp, n)
            open(p, "wb").write(b"test\n")
            files.append(p)
        self.g = Gush("profile", port, files=files, extra=["+warp"])
        self.v = self.g.v
        self.r = Resolver()
        self.dl = self.r.d
        self.kl = self.r.k

    def byte(self, a):
        return self.v.mem_get(a, a)[0]

    def button(self, x, y, down):
        v = self.v
        if down:
            v.mem_set(0x3A, bytes([x & 0xFF, x >> 8, y]))
        v.mem_set(0x8505, b"\x00" if down else b"\x80")
        v.mem_set(0x39, bytes([self.byte(0x39) | 0x20]))

    def click(self, x, y, settle=2.0):
        self.button(x, y, True)
        self.v.resume()
        time.sleep(0.4)
        self.v.ping()
        self.button(x, y, False)
        self.v.resume()
        time.sleep(settle)
        self.v.ping()

    def sample(self, done, limit=5.0, step=0.004):
        """Resume and sample the PC until done() (checked at each sample)
        or LIMIT seconds; returns the routine names in order."""
        v, r = self.v, self.r
        ko, do = self.kl["ovCur"], self.dl["curOvl"]
        out = []
        t0 = time.time()
        while time.time() - t0 < limit:
            v.resume()
            time.sleep(step)
            v.ping()
            pc = v.regs_get()["PC"]
            out.append(r.name(pc, self.byte(ko), self.byte(do)))
            if done():
                break
        return out

    def stop(self):
        self.g.stop()


def scenario_click(s, reps):
    """A click on a row (alternating two rows): release -> dblClickCount set."""
    v = s.v
    s.g.runsys("GeoUltra Desktop", wait=6)
    lt, rh = s.byte(s.dl["listTop"]), s.byte(s.dl["rowH"])
    n = s.byte(s.dl["sideCount"])
    codes = bytes(v.mem_get(s.dl["sideLetters"], s.dl["sideLetters"] + n - 1))
    top = s.byte(s.dl["sideTops"] + codes.index(b"b"))
    s.click(30, top + 4, 4)
    names, frames = [], []
    for i in range(reps):
        y = lt + rh * (2 + i % 2) + 4
        while s.byte(DBL_CLICK):
            v.resume()
            time.sleep(0.1)
            v.ping()
        s.button(150, y, True)
        v.resume()
        time.sleep(0.3)
        v.ping()
        s.button(150, y, False)
        v.mem_set(DBL_CLICK, b"\xff")       # (counts frames until the click sets it)
        last = [0xFF]

        def done():
            b = s.byte(DBL_CLICK)
            if b > 30:                      # (still counting down from $FF)
                last[0] = b
                return False
            return True
        got = s.sample(done)
        frames.append(0xFF - last[0])
        names += got
        time.sleep(0.2)
    return names, frames


SCENARIOS = {"click": scenario_click}


def report(title, names, frames):
    c = collections.Counter(names)
    total = sum(c.values())
    print("== %s: %d samples" % (title, total))
    if frames:
        print("   frames per action:", frames)
    for name, n in c.most_common(30):
        print("   %5.1f%%  %s" % (100.0 * n / total, name))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenarios", nargs="*", default=["click"])
    ap.add_argument("--reps", type=int, default=8)
    a = ap.parse_args()
    s = Session()
    try:
        for name in a.scenarios:
            names, frames = SCENARIOS[name](s, a.reps)
            report(name, names, frames)
    finally:
        s.stop()


if __name__ == "__main__":
    main()
