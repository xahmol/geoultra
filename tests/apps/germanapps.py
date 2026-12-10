#!/usr/bin/env python3
"""German GEOS programs on GeoUltra in VICE (issue #32, Werner Weicht's
report on forum64.de): each run twice, with the English character set and
with the German one (tools/dev/harness/germanhook.py, as [system]
charset=de does at the cold start), the same screen part compared:
1. the German DeskPack's Calendar (Calendar I V1.2) in March 2027: "März
   2027" with the German set, "M{rz 2027" with the English one;
2. the installed German geoWrite 2.1 (GEOS 2.5's application disk): its
   first dialog's "auswählen" ("ausw{hlen" in English); then with the
   German set a new document with ä ö ü ß Ä Ö Ü § typed as German GEOS
   codes them ({ | } ~ [ \\ ] @): the screen kept for a look.
The disks are the user's own German GEOS set (GEOS_DE_DIR, default
~/geos-dev/german; never committed): without them the test is skipped.
Screens: build/harness/de/*.png.
Usage: tests/apps/germanapps.py
"""
import os
import subprocess
import sys

from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "build", "harness", "de")
DE = os.environ.get("GEOS_DE_DIR", os.path.expanduser("~/geos-dev/german"))
DESKPACK = os.path.join(DE, "apps", "deskpack-deinstalliert-fixed2_DE", "deskpack.d64")
GW_DISK = os.path.join(DE, "GEOS64_V2.5_DE_installiert", "Geos25D1S2.D64")
APPRUN = os.path.join(ROOT, "tools", "dev", "harness", "apprun.py")
HOOK = os.path.join(ROOT, "tools", "dev", "harness", "germanhook.py")
GEOSDISK = os.path.join(ROOT, "tools", "geosdisk.py")
CAL_TITLE = (200, 64, 380, 84)      # the month's title (2x pixels)
GW_WORD = (330, 82, 420, 100)       # "auswählen"'s "wählen" in the first dialog
GW_TEXT = (0, 74, 400, 116)         # the document's first two lines


def run(disk, name, png, german, march=False, events=()):
    env = dict(os.environ, GEOS_APPS_DISK=disk, APPRUN_PREHOOK=HOOK, APPRUN_PORT="6812",
               DE_GERMAN="1" if german else "0", DE_MARCH="1" if march else "")
    r = subprocess.run([sys.executable, APPRUN, "--wait", "18", "--bypass", "--out", png, name] + list(events),
                       env=env, capture_output=True, text=True, timeout=600)
    return "application running" in r.stdout


def crop(png, box):
    return Image.open(png).convert("RGB").crop(box)


def main():
    if not (os.path.exists(DESKPACK) and os.path.exists(GW_DISK)):
        print("germanapps: skipped (no German GEOS disks in %s)" % DE)
        return
    os.makedirs(OUT, exist_ok=True)
    ok = True

    def check(title, got, want):
        nonlocal ok
        good = got == want
        ok = ok and good
        print("%s %s: %s" % ("pass" if good else "FAIL", title, got if good else "%s, expected %s" % (got, want)),
              flush=True)

    cal = os.path.join(OUT, "deskpack.d64")
    if os.path.exists(cal):
        os.remove(cal)
    tmp = os.path.join(OUT, "x")
    os.makedirs(tmp, exist_ok=True)
    subprocess.run([sys.executable, GEOSDISK, "extract", DESKPACK, "calendar", "--out=" + tmp],
                   check=True, capture_output=True)
    subprocess.run([sys.executable, GEOSDISK, "new", cal, "--name=DE CAL"], check=True, capture_output=True)
    subprocess.run([sys.executable, GEOSDISK, "add", cal, os.path.join(tmp, "calendar.cvt")],
                   check=True, capture_output=True)
    gw = os.path.join(OUT, "geos25-apps.d64")
    open(gw, "wb").write(open(GW_DISK, "rb").read())                 # (a copy: it is written)

    en, de = os.path.join(OUT, "cal-en.png"), os.path.join(OUT, "cal-de.png")
    check("Calendar, English set: runs", run(cal, "calendar", en, False, True), True)
    check("Calendar, German set: runs", run(cal, "calendar", de, True, True), True)
    check("its title differs (März, not M{rz)",
          ImageChops.difference(crop(en, CAL_TITLE), crop(de, CAL_TITLE)).getbbox() is not None, True)

    en, de = os.path.join(OUT, "gw-en.png"), os.path.join(OUT, "gw-de.png")
    check("geoWrite, English set: runs", run(gw, "GEOWRITE", en, False), True)
    doc = os.path.join(OUT, "gw-doc.png")
    check("geoWrite, German set: runs", run(gw, "GEOWRITE", doc, True, events=(
        "s:" + de, "186,63,p", "186,63,r", "w:3", "k:Umlaut", "k:#13", "w:8",
        "k:Gr}~e: {|}~ [\\]@", "k:#13", "k:M{rz", "w:2")), True)
    check("its first dialog's word differs (wählen, not w{hlen)",
          ImageChops.difference(crop(en, GW_WORD), crop(de, GW_WORD)).getbbox() is not None, True)
    check("the document has its typed lines",
          crop(doc, GW_TEXT).convert("L").getextrema()[0] < 100, True)
    print("germanapps: all passed" if ok else "germanapps: FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
