#!/usr/bin/env python3
"""Names with "/" in them in gush (issue #26; GEOS allows "/" in a name,
the file engine's paths use it between parts): drive C a D64 with a SEQ
file named MONTH/YEAR (Bruce Thomas's Photo Album case). In a path the
name's "/" is typed as \\/ (gush.inc NAME_SLASH; enginepath.s Part turns
it back); ls shows the name as it is; cat and cp by that path; <-
completion writes \\/; a pattern (MON*) finds it; rm -f; an error about such
a path shows the "/".
Usage: tests/gush/g25.py
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gushvice import Gush, OUT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GEOSDISK = os.path.join(ROOT, "tools", "geosdisk.py")
KEY_LARROW = 20
TEXT = b"twelve photos\r"
SPT = [0] + [21] * 17 + [19] * 7 + [18] * 6 + [17] * 5


def off(t, s):
    return (sum(SPT[1:t]) + s) * 256


def image():
    """d25-c.d64: MONTH/YEAR (added as MONTHxYEAR, its directory entry's
    name patched: a PC file name cannot hold "/")."""
    seq = os.path.join(OUT, "MONTHxYEAR")
    open(seq, "wb").write(TEXT)
    d64 = os.path.join(OUT, "g25-c.d64")
    if os.path.exists(d64):
        os.remove(d64)
    for args in (["new", d64, "--name=g25"], ["add", d64, seq, "--seq"]):
        subprocess.run([sys.executable, GEOSDISK] + args, check=True, capture_output=True)
    img = bytearray(open(d64, "rb").read())
    d = off(18, 1)
    name = bytes(img[d + 5:d + 21])
    assert name.startswith(b"MONTHxYEAR"), name
    img[d + 5 + 5] = ord("/")
    open(d64, "wb").write(img)
    return d64


def main():
    os.makedirs(OUT, exist_ok=True)
    os.environ["APPRUN_DRIVE_C"] = image()
    g = Gush("g25", 6805, [])
    check = g.check
    lb = g.lbl["lineBuf"]
    ln = g.lbl["lineLen"]

    def out(line, n=1, settle=4.0):
        g.run(line, settle=settle)
        rows = g.lines()
        return rows[-1 - n:-1] if n > 1 else rows[-2]

    def line():
        n = g.v.mem_get(ln, ln)[0]
        return bytes(g.v.mem_get(lb, lb + 80))[:n].decode("latin1")
    try:
        g.start()
        check("ls /c: the name with its /", "MONTH/YEAR" in out("ls /c").split(), True)
        check("cat /c/MONTH\\/YEAR", out("cat /c/MONTH\\/YEAR"), TEXT.decode().strip())
        g.keys("cat /c/MON")
        g.keys([KEY_LARROW], settle=2)
        check("<- completion writes \\/", line(), "cat /c/MONTH\\/YEAR ")
        g.keys("\r", settle=3)
        check("and the completed line runs", g.lines()[-2], TEXT.decode().strip())
        check("a pattern finds it (shown with its /)", out("echo /c/MON*"), "/c/MONTH/YEAR")
        out("cp /c/MONTH\\/YEAR /b", settle=6)
        check("cp to /b: there", "MONTH/YEAR" in out("ls /b").split(), True)
        check("cat the copy", out("cat /b/MONTH\\/YEAR"), TEXT.decode().strip())
        out("cp /c/MON* /b/copy2", settle=6)
        check("cp by a pattern, to a new name", out("cat /b/copy2"), TEXT.decode().strip())
        out("rm -f /b/MONTH\\/YEAR", settle=4)
        check("rm: gone", "MONTH/YEAR" in out("ls /b").split(), False)
        err = out("cat /c/NO\\/SUCH")
        check("an error shows the path with its /", err.startswith("gush: cat: /c/NO/SUCH"), True)
        check("a folder part still splits at /", out("cat /c/MONTH/YEAR").startswith("gush: cat: "), True)
        g.png("g25")
    finally:
        g.stop()
    print("g25: all passed" if g.ok else "g25: FAILED")
    sys.exit(0 if g.ok else 1)


if __name__ == "__main__":
    main()
