#!/usr/bin/env python3
"""gufetch in VICE (src/cmds/gufetch.s, /e/bin): the system at a glance.
VICE has no Ultimate: "no Ultimate", 1 MHz, "no network"; the version
and build from the kernal's information block; drives a-d as the
harness mounts them, e the system disk; tasks 1, nothing printing, the
theme's default (no SETTINGS.INI). `gufetch -s` the same lines without
the logo; `gufetch` with the logo beside the first four; wrong words
refused. The network and the machine's name: gu64.py on the U64.
Usage: tests/gush/g24.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gushvice import Gush, OUT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LABELS = ["GeoUltra", "build", "machine", "speed", "memory", "drive", "drive", "drive", "drive", "drive",
          "tasks", "printing", "theme", "address", "date"]


def version():
    """The Makefile's version: (major, minor, patch)."""
    v = {}
    for line in open(os.path.join(ROOT, "Makefile")):
        for key in ("VERSION_MAJOR", "VERSION_MINOR", "VERSION_PATCH"):
            if line.startswith(key) and "=" in line:
                v[key] = line.split("=", 1)[1].strip()
    return "%s.%s.%s" % (v["VERSION_MAJOR"], v["VERSION_MINOR"], v["VERSION_PATCH"])


def main():
    os.makedirs(OUT, exist_ok=True)
    g = Gush("g24", 6804, [])
    check = g.check

    def out(line, n=1, settle=6.0):
        g.run(line, settle=settle)
        rows = g.lines()
        return rows[-1 - n:-1] if n > 1 else rows[-2]
    try:
        g.start()
        rows = out("gufetch -s", len(LABELS), settle=10)
        print("gufetch -s:", rows)
        check("gufetch -s: the lines' labels", [r.split()[0] if r.split() else "" for r in rows], LABELS)
        check("the version", rows[0], "GeoUltra " + version())
        check("the build stamp", rows[1].split()[1][:2], "20")
        check("no Ultimate in VICE", rows[2].split(None, 1)[1], "no Ultimate")
        check("1 MHz without turbo registers", rows[3].split(None, 1)[1], "1 MHz")
        check("the REU line", rows[4].split(None, 1)[1].startswith("REU 16 MB; programs "), True)
        check("drives a-e: their letters", [r.split()[1] for r in rows[5:10]], ["a", "b", "c", "d", "e"])
        check("drive a (VICE's 1541, no image): type and free blocks",
              (rows[5].split()[2], rows[5].split()[-1]), ("1541", "free"))
        check("drive c: empty", rows[7], "drive c  empty")
        check("drive e: the system disk", rows[9].startswith("drive e  system ")
              and rows[9].endswith(" free"), True)
        check("every line fits beside the logo (38 columns)", max(len(r) for r in rows) <= 38, True)
        worst = "drive c  native " + "n" * 10 + "~ 65535 free"             # (the longest
        check("the longest drive line fits too", len(worst) <= 38, True)  # a drive gives)
        check("tasks: 1", rows[10].split()[1], "1")
        check("printing: nothing", rows[11].split(None, 1)[1], "nothing waiting")
        check("theme: the default", rows[12].split(None, 1)[1], "GeoUltra")
        check("address: no network in VICE", rows[13].split(None, 1)[1], "no network")
        full = out("gufetch", len(LABELS), settle=10)
        g.png("g24")
        check("gufetch: the logo beside the first four lines",
              [r[:14] for r in full[:4]], ["  ___ _   _   ", " / __| | | |  ", "| (_ | |_| |  ", " \\___|\\___/   "])
        same = [n for n in range(len(LABELS)) if n != len(LABELS) - 1]               # (the time)
        check("and the same lines after it", [full[n][14:] for n in same], [rows[n] for n in same])
        check("wrong words refused", out("gufetch -x"), "gush: gufetch: wrong words (see help)")
        g.run("gufetch -s > /b/fetch.txt", settle=10)
        got = out("cat /b/fetch.txt", len(LABELS), settle=6)
        same = [n for n in range(len(LABELS)) if n not in (6, len(LABELS) - 1)]   # (b's free blocks, the time)
        check("gufetch -s into a file", [got[n] for n in same], [rows[n] for n in same])
    finally:
        g.stop()
    print("g24: all passed" if g.ok else "g24: FAILED")
    sys.exit(0 if g.ok else 1)


if __name__ == "__main__":
    main()
