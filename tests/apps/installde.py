#!/usr/bin/env python3
"""Install mode (src/kernal/bypass.s, FE_INSTALL; the user's decision of
2026-12-11): German geoWrite 2.1 from a D64 copy of the M&T GEOS 64 2.0
applications disk (D1B, made from its G64), not installed, whose
first-run check refuses a RAM drive. Without install mode it says "nicht
auf dieser Disk installierbar"; with it (tools/dev/harness/installhook.py)
"geoWrite 2.1 installiert."; then, in a new start on the same REU (install
mode and the bypass off), the installed geoWrite starts: its own first box
("Diskette fast voll": D1B is nearly full), not the refusal.
The disk is the user's own (GEOS_DE_DIR, default ~/geos-dev/german; never
committed): without it the test is skipped. Screens: build/harness/de/inst*.png.
Usage: tests/apps/installde.py
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "build", "harness", "de")
DE = os.environ.get("GEOS_DE_DIR", os.path.expanduser("~/geos-dev/german"))
D1B = os.path.join(DE, "d64-from-g64", "GEOS64_V2.0_M&T_DE_uninstalliert__GEOS64_V2.0_D1B.d64")
APPRUN = os.path.join(ROOT, "tools", "dev", "harness", "apprun.py")
HOOK = os.path.join(ROOT, "tools", "dev", "harness", "installhook.py")
REU = os.path.join(ROOT, "build", "harness", "reu-apps.bin")
OK_XY = "223,110"               # the box's OK (1x)


def run(disk, png, install, keep, events=()):
    env = dict(os.environ, GEOS_APPS_DISK=disk, APPRUN_PORT="6814")
    env.pop("APPRUN_PREHOOK", None)
    if install:
        env["APPRUN_PREHOOK"] = HOOK
    if keep:
        env["APPRUN_KEEP_REU"] = "1"
    else:
        env.pop("APPRUN_KEEP_REU", None)
    subprocess.run([sys.executable, APPRUN, "--wait", "25", "--out", png, "GEOWRITE"] + list(events),
                   env=env, capture_output=True, text=True, timeout=600)
    return png


def text_rows(png):
    """The box's first text row as set pixels per column (2x pixels)."""
    from PIL import Image
    im = Image.open(png).convert("L")
    return bytes(1 if im.getpixel((x, y)) < 120 else 0 for y in range(84, 100, 2) for x in range(160, 620, 2))


def main():
    if not os.path.exists(D1B):
        print("installde: skipped (no German GEOS disks in %s)" % DE)
        return
    os.makedirs(OUT, exist_ok=True)
    ok = True

    def check(title, got, want):
        nonlocal ok
        good = got == want
        ok = ok and good
        print("%s %s: %s" % ("pass" if good else "FAIL", title, got if good else "%s, expected %s" % (got, want)),
              flush=True)

    disk = os.path.join(OUT, "d1b-inst.d64")    # (apprun's REU holds the copy;
    shutil.copyfile(D1B, disk)                  # the file stays as it was)
    os.chmod(disk, 0o644)
    p = lambda n: os.path.join(OUT, n)         # noqa: E731
    if os.path.exists(REU):
        os.remove(REU)
    refused = run(disk, p("inst-refused.png"), False, False)
    if os.path.exists(REU):
        os.remove(REU)
    run(disk, p("inst-after.png"), True, True,
        ["s:" + p("inst-done.png"), OK_XY + ",-", OK_XY + ",p", OK_XY + ",r", "w:5"])
    again = run(disk, p("inst-again.png"), False, True)
    r, d, a = text_rows(refused), text_rows(p("inst-done.png")), text_rows(again)
    check("a box without install mode (the refusal)", any(r), True)
    check("with install mode: another box (installed)", any(d) and d != r, True)
    check("the installed geoWrite started again: its own box, neither of those",
          any(a) and a != r and a != d, True)
    if os.path.exists(REU):
        os.remove(REU)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
