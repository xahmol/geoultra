#!/usr/bin/env python3
"""GeoUltra on the U64: the backup copy's settings (#17; src/kernal/busy.s,
writeback.s, mount.s; drvflags.inc BACKUP_LARGE, the user's decision of
2026-12-11: by default only images up to 2 MB get one; backup=all every
image, backup=off none). The hourglass itself is checked in VICE (tests/kernal/busy.py):
a D64's write-back with its backup takes about 0.2 s here, too short to
see from outside, and a larger image needs REU room the user's mounted
images may not leave.

An empty D64 made here (c1541) as test/img/gubk.d64, gone into like a
folder (the file engine), a file written into it: on its FE_CLOSE the
image is written back, before that its backup copy made in
GEOULTRA/BACKUP/ (with the default settings). Then
with SETTINGS.INI [system] backup=off and a fresh start: the same write
makes no backup. The user's SETTINGS.INI and HIBERNAT.BIN are set aside
and put back (compared); the test image, its folder and the backups are
deleted. MOUNTS.INI is set aside too (no drives mounted: REU room for
the large image) and put back. Also a DNP of 40 tracks (2.5 MB, made with FE_MKIMG as
test/img/gubig.dnp): with the default settings no backup copy, with
backup=all one.
Usage: tests/engine/backupu64.py [build/geoultra64.crt]
"""
import ftplib
import io
import os
import sys
import subprocess
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from feu64 import U64  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
import localcfg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOME = "/USB0/GEOULTRA"
DIR = HOME + "/test/img"
IMG = DIR + "/gubk.d64"
UIMG = "/usb0/geoultra/test/img/gubk.d64"
BACKUP = HOME + "/BACKUP/gubk.d64"
BIG = DIR + "/gubig.dnp"
UBIG = "/usb0/geoultra/test/img/gubig.dnp"
BIG_BACKUP = HOME + "/BACKUP/gubig.dnp"
FE_MKIMG = 24
FE_CLOSE, FE_OPEN, FE_WRITE = 4, 13, 15
FO_WRITE = 1
DATA = 0x6000
SPRITE0 = 0x8A00
GLASS = bytes.fromhex("ffe000802000")        # (inc/hourglass.inc's first two rows)


def main():
    crt = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "geoultra64.crt")
    u = U64()
    ok = True

    def check(title, got, want):
        nonlocal ok
        good = got == want
        ok = ok and good
        print("%s %s: %s" % ("pass" if good else "FAIL", title, got if good else "%s, expected %s" % (got, want)))

    def ftp():
        f = ftplib.FTP(u.ip, timeout=60)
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

    def write_one(name, img=IMG, uimg=UIMG, backup_path=BACKUP, fresh=True):
        """A file written into the image; (X of FE_CLOSE, the file in the
        image file, a backup there afterwards)."""
        if fresh:
            put(img, orig)
        delete(backup_path)
        x, h, _ = u.fe(FE_OPEN, s0=uimg + "/" + name, r2=FO_WRITE, timeout=120)
        if x:
            print("  FE_OPEN in the image: X = $%02X" % x)
        u.write(DATA, b"busy\r")
        u.fe(FE_WRITE, y=h, r1=DATA, r2=5)
        t = time.time()
        x = u.fe(FE_CLOSE, y=h, timeout=120)[0]
        print("  FE_CLOSE took %.2f s" % (time.time() - t))
        data = get(img)
        return x, data is not None and name.encode() in data, get(backup_path) is not None

    def with_backup(text, value=b"off"):
        lines = [l for l in text.split(b"\r\n") if not l.lower().startswith(b"backup=")]
        for i, l in enumerate(lines):
            if l.strip().lower() == b"[system]":
                lines.insert(i + 1, b"backup=" + value)
                return b"\r\n".join(lines)
        t = b"\r\n".join(lines)
        if t and not t.endswith(b"\r\n"):
            t += b"\r\n"
        return t + b"[system]\r\nbackup=" + value + b"\r\n"

    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "gubk.d64")
        subprocess.run([localcfg.C1541, "-format", "busy test,bk", "d64", p], check=True, capture_output=True)
        orig = open(p, "rb").read()
    ini = get(HOME + "/SETTINGS.INI")
    hib = get(HOME + "/HIBERNAT.BIN")
    mounts = get(HOME + "/MOUNTS.INI")
    f = ftp()
    try:
        f.mkd(DIR)
    except ftplib.error_perm:
        pass
    f.quit()
    try:
        put(HOME + "/MOUNTS.INI", b"[drives]\r\n")
        delete(HOME + "/HIBERNAT.BIN")
        u.boot(crt)
        time.sleep(20)
        x, there, backup = write_one("BUSY1")
        check("default: written back (FE_CLOSE; the file in the image)", (x, there), (0, True))
        check("default: the backup copy made first", backup, True)
        check("default: the pointer not left an hourglass", u.read(SPRITE0, 6) != GLASS, True)
        delete(BIG)
        u.text(0x6100, "BIG")
        x = u.fe(FE_MKIMG, s0=UBIG, r1=0x6100, r2=40, timeout=180)[0]
        check("a DNP of 40 tracks made (FE_MKIMG)", x, 0)
        x, there, backup = write_one("BIG1", BIG, UBIG, BIG_BACKUP, fresh=False)
        check("default, the 2.5 MB DNP: written back", (x, there), (0, True))
        check("default, the 2.5 MB DNP: no backup copy (larger than 2 MB)", backup, False)
        delete(HOME + "/HIBERNAT.BIN")
        put(HOME + "/SETTINGS.INI", with_backup(ini or b"", b"all"))
        u.boot(crt)
        time.sleep(20)
        x, there, backup = write_one("BIG2", BIG, UBIG, BIG_BACKUP, fresh=False)
        check("backup=all, the 2.5 MB DNP: written back", (x, there), (0, True))
        check("backup=all, the 2.5 MB DNP: the backup copy made", backup, True)
        delete(HOME + "/HIBERNAT.BIN")
        put(HOME + "/SETTINGS.INI", with_backup(ini or b""))
        u.boot(crt)
        time.sleep(20)
        x, there, backup = write_one("BUSY2")
        check("backup=off: written back", (x, there), (0, True))
        check("backup=off: no backup copy", backup, False)
    finally:
        delete(HOME + "/HIBERNAT.BIN")
        if ini is not None:
            put(HOME + "/SETTINGS.INI", ini)
        else:
            delete(HOME + "/SETTINGS.INI")
        if hib is not None:
            put(HOME + "/HIBERNAT.BIN", hib)
        if mounts is not None:
            put(HOME + "/MOUNTS.INI", mounts)
        else:
            delete(HOME + "/MOUNTS.INI")
        for p in (IMG, BACKUP, BIG, BIG_BACKUP):
            delete(p)
        f = ftp()
        try:
            f.rmd(DIR)
        except ftplib.error_perm:
            pass
        f.quit()
        check("SETTINGS.INI as it was", get(HOME + "/SETTINGS.INI") == ini, True)
        check("MOUNTS.INI as it was", get(HOME + "/MOUNTS.INI") == mounts, True)
    print("backupu64: %s" % ("all passed" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
