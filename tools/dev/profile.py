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

One scenario a run gives the cleanest numbers: a scenario after another
starts in the state the last one left (a menu open, another drive shown).

Scenarios: click (a click on a list row: from the release until the
double-click time starts, issue #7/#12); drive (drive A's list, the
GEOS 2.0 disk, from a click on its sidebar line), menu (the file menu
opened): these from the action
until the CPU is back in MainLoop's idle round for IDLE_RUN samples in a
row, counted with the kernal's frameCount.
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
IDLE_RUN = 25                               # idle samples in a row: the action done
IDLE = {"k:MainLoop", "k:PtrPic", "k:PtrCopy", "k:HandleInput", "k:TimeUpdate", "k:FromBCD", "k:RunProcesses",
        "k:WakeSleepers", "k:TaskCheck", "k:RtcCheck", "k:IconTick", "k:ProcessTimers",
        "k:MainLoopCall", "d:ClockTick", "d:SpoolTick", "k:IrqEntry", "k:InterruptMain",
        "k:KeyScan", "k:CheckMousePos", "k:UpdateMouse", "k:SleepTick", "k:WbCheck",
        "k:MenuTick", "k:PosSprite", "k:Classify", "k:Emit"}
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

    def desk(self):
        """GeoUltra's desktop started (once), drive B shown; its list's
        geometry."""
        if getattr(self, "started", False):
            return
        v = self.v
        self.g.runsys("GeoUltra Desktop", wait=6)
        self.lt, self.rh = self.byte(self.dl["listTop"]), self.byte(self.dl["rowH"])
        n = self.byte(self.dl["sideCount"])
        self.codes = bytes(v.mem_get(self.dl["sideLetters"], self.dl["sideLetters"] + n - 1))
        self.click(30, self.side("b") + 4, 4)
        self.started = True

    def side(self, letter):
        """A drive's sidebar line (its top)."""
        return self.byte(self.dl["sideTops"] + self.codes.index(letter.encode()))

    def measure(self, act, limit=20.0):
        """act() (with the CPU stopped), then samples until IDLE_RUN idle
        ones in a row: (the routines of the busy samples, frames until the
        last busy one)."""
        v, r = self.v, self.r
        fc, ko, do = self.kl["frameCount"], self.kl["ovCur"], self.dl["curOvl"]
        act()
        last = self.byte(fc)
        frames, busy_frames, run, names = 0, 0, 0, []
        t0 = time.time()
        while time.time() - t0 < limit:
            v.resume()
            time.sleep(0.004)
            v.ping()
            now = self.byte(fc)
            frames += (now - last) & 0xFF
            last = now
            name = r.name(v.regs_get()["PC"], self.byte(ko), self.byte(do))
            if name in IDLE:
                run += 1
                if run >= IDLE_RUN:
                    break
            else:
                run = 0
                names.append(name)
                busy_frames = frames
        return names, busy_frames

    def press(self, x, y):
        """A click as a person makes it: pressed, released once MainLoop
        took the press (the release follows by the driver's way)."""
        v = self.v
        self.button(x, y, True)
        for _ in range(50):
            v.resume()
            time.sleep(0.02)
            v.ping()
            if not self.byte(0x39) & 0x20:
                break
        self.button(x, y, False)

    def stop(self):
        self.g.stop()


def scenario_click(s, reps):
    """A click on a row (alternating two rows): release -> dblClickCount set."""
    v = s.v
    s.desk()
    s.click(30, s.side("b") + 4, 4)
    lt, rh = s.lt, s.rh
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


def repeat(s, reps, before, act):
    """reps x: before() (unmeasured), then act measured."""
    names, frames = [], []
    for _ in range(reps):
        before()
        n, f = s.measure(act)
        names += n
        frames.append(f)
        time.sleep(0.2)
    return names, frames


def scenario_drive(s, reps):
    """Drive A's list (the GEOS 2.0 disk) from its sidebar line (B first)."""
    s.desk()
    return repeat(s, reps, lambda: s.click(30, s.side("b") + 4, 3),
                  lambda: s.press(30, s.side("a") + 4))


def scenario_menu(s, reps):
    """The file menu opened (and closed again, unmeasured, by a click aside)."""
    s.desk()
    return repeat(s, reps, lambda: s.click(200, 100, 2), lambda: s.press(44, 5))


SCENARIOS = {"click": scenario_click, "drive": scenario_drive, "menu": scenario_menu}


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
