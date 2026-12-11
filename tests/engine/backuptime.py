#!/usr/bin/env python3
"""GeoUltra on the U64: how long the first save to an image takes with
and without its backup copy, at 1 MHz and at 64 MHz (for the manual's
"The backup copy"; #17). Not part of a suite: a measurement.

Images in test/img (made here: a D64 and a D81 with c1541, DNPs of 32
and 128 tracks with FE_MKIMG), gone into like folders (the file engine):
per image a file written twice; the first FE_CLOSE makes the backup copy
(with backup=all) and writes the image back, the second only writes it
back. Per combination of backup=all / backup=off and the speed step
(FE_TURBO 0: 1 MHz, 15: 64 MHz) a fresh start. The user's SETTINGS.INI,
MOUNTS.INI and HIBERNAT.BIN are set aside and put back; the test images
and their backups deleted.
Usage: tests/engine/backuptime.py [build/geoultra64.crt]
"""
import ftplib
import io
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from feu64 import U64  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
import localcfg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOME = "/USB0/GEOULTRA"
DIR = HOME + "/test/img"
UDIR = "/usb0/geoultra/test/img"
FE_CLOSE, FE_OPEN, FE_WRITE, FE_MKIMG, FE_TURBO = 4, 13, 15, 24, 25
DATA = 0x6000
SPRITE0 = 0x8A00
GLASS = bytes.fromhex("ffe000802000")        # (inc/hourglass.inc's first two rows)
IMAGES = [("gut.d64", None), ("gut.d81", None), ("gut2.dnp", 32), ("gut8.dnp", 128)]
if os.environ.get("ONLY"):                       # one image only (REU room)
    IMAGES = [i for i in IMAGES if i[0] == os.environ["ONLY"]]
DRIVE = {"gut.d64": "a", "gut.d81": "b", "gut2.dnp": "c", "gut8.dnp": "d"}
TEST_MOUNTS = ("[drives]\r\n" + "".join("%s=%s/%s\r\n" % (DRIVE[n].upper(), UDIR, n)
                                         for n, _ in IMAGES)).encode()


def main():
    crt = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "geoultra64.crt")
    u = U64()

    def ftp():
        f = ftplib.FTP(u.ip, timeout=120)
        f.login()
        return f

    def get(path):
        f = ftp()
        b = io.BytesIO()
        try:
            f.retrbinary("RETR " + path, b.write)
        except ftplib.error_perm:
            f.quit()
            return None
        f.quit()
        return b.getvalue()

    def put(path, data):
        f = ftp()
        f.storbinary("STOR " + path, io.BytesIO(data))
        f.quit()

    def delete(path):
        f = ftp()
        try:
            f.delete(path)
        except ftplib.error_perm:
            pass
        f.quit()

    def settings(text, value):
        lines = [l for l in text.split(b"\r\n") if l and not l.lower().startswith(b"backup=")]
        for i, l in enumerate(lines):
            if l.strip().lower() == b"[system]":
                lines.insert(i + 1, b"backup=" + value)
                return b"\r\n".join(lines) + b"\r\n"
        return b"\r\n".join(lines) + b"\r\n[system]\r\nbackup=" + value + b"\r\n"

    def save(name, fname):
        """A file written into the image, closed; then the write-back
        timed as the user sees it: how long the pointer is an hourglass
        (busy.s KGlass in sprite 0's picture; it starts about 3 s after the
        write, writeback.s WB_DELAY). Returns its seconds, or None."""
        x, h, _ = u.fe(FE_OPEN, s0="/" + DRIVE[name] + "/" + fname, r2=1, timeout=180)
        if x:
            return None
        u.write(DATA, b"time\r")
        u.fe(FE_WRITE, y=h, r1=DATA, r2=5)
        if u.fe(FE_CLOSE, y=h, timeout=300)[0]:
            return None
        t0 = time.time()
        start = None
        while time.time() - t0 < 120:
            glass = u.read(SPRITE0, 6) == GLASS
            now = time.time()
            if glass and start is None:
                start = now
            elif not glass and start is not None:
                return round(now - start, 1)
            elif start is None and now - t0 > 15:
                return 0.0              # (never seen: shorter than a poll)
        return None

    ini = get(HOME + "/SETTINGS.INI") or b""
    hib = get(HOME + "/HIBERNAT.BIN")
    mounts = get(HOME + "/MOUNTS.INI")
    f = ftp()
    try:
        f.mkd(DIR)
    except ftplib.error_perm:
        pass
    f.quit()
    results = []
    try:
        put(HOME + "/MOUNTS.INI", b"[drives]\r\n")
        with tempfile.TemporaryDirectory() as d:
            for name, tracks in IMAGES:
                if tracks is None:
                    p = os.path.join(d, name)
                    subprocess.run([localcfg.C1541, "-format", "time,ti", name[-3:], p],
                                   check=True, capture_output=True)
                    put(DIR + "/" + name, open(p, "rb").read())
        delete(HOME + "/HIBERNAT.BIN")              # the DNPs made first, nothing
        u.boot(crt)                                 # mounted
        time.sleep(20)
        u.text(0x6100, "TIME")
        for name, tracks in IMAGES:
            if tracks:
                delete(DIR + "/" + name)
                x = u.fe(FE_MKIMG, s0=UDIR + "/" + name, r1=0x6100, r2=tracks, timeout=300)[0]
                print("made %s: X = $%02X" % (name, x), flush=True)
        put(HOME + "/MOUNTS.INI", TEST_MOUNTS)      # then mounted as A-D
        for backup in ((b"all",) if os.environ.get("ONLY") else (b"all", b"off")):
            for step in (0, 15):
                delete(HOME + "/HIBERNAT.BIN")
                put(HOME + "/SETTINGS.INI", settings(ini, backup))
                u.boot(crt)
                time.sleep(30)
                x, _, regs = u.fe(FE_TURBO, r2=step)
                print("backup=%s, step %d (X $%02X)" % (backup.decode(), step, x), flush=True)
                for name, _ in IMAGES:
                    delete(HOME + "/BACKUP/" + name)
                    first = save(name, "T%d%s1" % (step, backup[:1].decode()))
                    second = save(name, "T%d%s2" % (step, backup[:1].decode()))
                    copied = get(HOME + "/BACKUP/" + name) is not None
                    print("  %-9s hourglass after the first save %s s, after the second %s s; backup copy: %s"
                          % (name, first, second, copied), flush=True)
                    results.append((backup.decode(), step, name, first, second))
    finally:
        delete(HOME + "/HIBERNAT.BIN")
        put(HOME + "/SETTINGS.INI", ini)
        if hib is not None:
            put(HOME + "/HIBERNAT.BIN", hib)
        if mounts is not None:
            put(HOME + "/MOUNTS.INI", mounts)
        for name, _ in IMAGES:
            delete(DIR + "/" + name)
            delete(HOME + "/BACKUP/" + name)
        f = ftp()
        try:
            f.rmd(DIR)
        except ftplib.error_perm:
            pass
        f.quit()
        print("put back: SETTINGS.INI %s, MOUNTS.INI %s" % (
            get(HOME + "/SETTINGS.INI") == ini, get(HOME + "/MOUNTS.INI") == mounts))
    for r in results:
        print(r)


if __name__ == "__main__":
    main()
