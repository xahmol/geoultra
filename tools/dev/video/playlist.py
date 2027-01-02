#!/usr/bin/env python3
"""The takes of GeoUltra's playlist (docs/ROADMAP.md), on the Ultimate 64 by u64rec.py.

  playlist.py [TAKE ...]     records them (none: all) into build/video/takes/TAKE,
                             with pictures at each mark and sheet.png

PROGRAMS (.env VIDEO_PROGRAMS): a native image with GEOS programs, the user's own;
the folders Writing (GEOWRITE first) and Graphics (GEOPAINT). Build the
cartridge, the samples, the packs and NETWORK.DNP first."""
import os
import subprocess
import sys
import traceback
import urllib.error
import urllib.request
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [HERE, os.path.join(ROOT, "tools")]
import localcfg                                             # noqa: E402
import u64rec                                               # noqa: E402

BUILD = os.path.join(ROOT, "build")
TAKES = os.path.join(BUILD, "video", "takes")
PROGRAMS = os.path.expanduser(localcfg.get("VIDEO_PROGRAMS", os.path.join(ROOT, "private", "videos", "programs64.dnp")))
K = u64rec.labels(os.path.join(BUILD, "desktop", "desktop.lbl"))
DISKS = "/usb0/GEOULTRA/disks/"
NOTES = "GeoUltra\r\n\r\nA plain text file on the Ultimate's USB stick.\r\nThe desktop shows it, gush types it with cat.\r\n"
# The toolbar's buttons
TB = 23
BACK, UP, ROOT_, VIEW, PANES, REFRESH, NEW, INFO, SETTINGS, GUSH = 15, 48, 63, 127, 143, 159, 183, 199, 288, 304


def tree(gateway=""):
    read = lambda *p: open(os.path.join(BUILD, *p), "rb").read()
    letters = os.path.join(BUILD, "video", "letters.d64")
    os.makedirs(os.path.dirname(letters), exist_ok=True)
    if os.path.exists(letters):
        os.remove(letters)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "geosdisk.py"), "new", letters, "--name=Letters"], check=True,
                   capture_output=True)
    out = {"disks/programs.dnp": open(PROGRAMS, "rb").read(), "disks/samples.d81": read("samples", "geoultra-samples.d81"),
           "disks/letters.d64": open(letters, "rb").read(), "disks/fonts.d81": read("samples", "geoultra-fonts.d81"),
           "documents/notes.txt": NOTES.encode(), "apps/NETWORK.DNP": read("NETWORK.DNP")}
    if gateway:
        out["data/gulliver/COMPANION.INI"] = ("[gulliver]\r\nformat=1\r\ngateway=http://%s\r\n" % gateway).encode()
    for n in sorted(os.listdir(os.path.join(BUILD, "packs"))):
        if n.endswith(".gul"):
            out["lang/" + n] = read("packs", n)
    return out


def ini(serial, mounts="AB", more=""):
    if mounts is None:                          # a first start
        return {}
    images = {"A": "programs.dnp", "B": "samples.d81", "C": "fonts.d81"}
    return {"MOUNTS.INI": "[geoultra]\nformat=1\n[drives]\n" + "".join("%s=%s%s\n" % (d, DISKS, images[d]) for d in mounts),
            "SETTINGS.INI": "[geoultra]\nformat=1\n[desktop]\ntheme=GeoUltra\nview=list\n[system]\nversion=1.0.0\nhibernate=0\n"
                            + serial + more + "[favourites]\n/usb0/GEOULTRA/disks\n/usb0/GEOULTRA/documents\n"}


class Desk:
    """The desktop's places, from its own tables."""
    def __init__(self, r):
        self.r = r

    def byte(self, name):
        return self.r.u.read(K[name], 1)[0]

    def side(self, code, x=30, after=True):
        u = self.r.u
        for _ in range(40):                     # (0 while the sidebar is made)
            count = self.byte("sideCount")
            if count:
                break
            self.r.wait(0.25)
        print("   side: %d lines" % count, flush=True)
        codes = u.read(K["sideLetters"], count)
        i = codes.index(ord(code) if isinstance(code, str) else code)
        self.r.click(x, u.read(K["sideTops"] + i, 1)[0] + 4)
        if after:
            self.r.still()

    def y(self, n):
        return self.byte("listTop") + n * self.byte("rowH") + 4

    def select(self, n, x=110):
        self.r.click(x, self.y(n))
        self.r.still(0.4)

    def open(self, n, x=110):
        self.r.open(x, self.y(n))


# Settings: the groups at the left, the tabs at the top, its buttons
LOOK, SYSTEM, STORAGE, PRINTING_ = (20, 24), (20, 40), (20, 56), (20, 72)
SAVE, OK = (283, 186), (156, 186)
MENU_GEOS, MENU_FILE, MENU_VIEW, MENU_CLIP = 14, 38, 62, 120


PRINT = 5                                       # geoWrite 2.1's file menu


def menu(r, x, *items):
    """A menu opened at X, then one item after the other: (x, line); stays at the last, not clicked."""
    r.click(x, 5)
    r.still(0.3)
    for ix, line in items[:-1]:
        r.click(ix, 14 + 14 * line + 7)
        r.still(0.3)
    if items:
        x, line = items[-1]
        r.move(x, 14 + 14 * line + 7)
        r.wait(0.5)


def pick(r, x, *items):
    """As menu(), and the last item chosen."""
    menu(r, x, *items)
    x, line = items[-1]
    r.click(x, 14 + 14 * line + 7, 0.3)
    r.change(15)


def program(r, seconds=2.5):
    """A program that starts: until its picture stands still for SECONDS."""
    r.change(25, seconds)


def start(r, d):
    r.mark("desktop")
    r.wait(1)


def views(r, d):
    r.wait(1.5)
    r.mark("start")
    d.side("a")
    r.wait(1.5)
    r.mark("list")
    for n in ("icons", "detailed", "listed"):
        r.click(VIEW, TB)
        r.still()
        r.wait(1.5)
        r.mark(n)
    d.open(3)
    r.wait(0.8)
    r.mark("folder")
    d.select(3)
    r.click(INFO, TB)
    r.still()
    r.wait(1.5)
    r.mark("info")


def mounting(r, d):
    r.wait(1)
    r.mark("start")
    d.side(0x80)
    r.wait(1)
    r.mark("disks")
    r.click(307, d.y(2))
    r.still()
    r.wait(1.2)
    r.mark("dialog")
    r.click(92, 96, 0.2)                        # C
    r.change()
    r.wait(1)
    r.mark("mounted")


def panes(r, d):
    d.side("b")
    r.wait(0.5)
    r.mark("start")
    r.click(PANES, TB)
    r.still()
    r.wait(1)
    r.mark("panes")
    r.click(50, d.y(3) - 8, 0.3)                # Letter
    r.still(0.4)
    r.mark("letter")
    r.drag(50, d.y(3) - 8, 230, d.y(6))
    r.change()
    r.wait(1)
    r.mark("dropped")
    r.click(200, d.y(1) - 8, 0.3)
    r.still(0.4)
    r.mark("right")


def themes(r, d):
    d.side("a")
    r.wait(0.5)
    r.mark("start")
    for line, name in ((2, "flat"), (7, "wheels"), (6, "night")):
        pick(r, MENU_VIEW, (80, 0), (160, line))
        r.wait(1.5)
        r.mark(name)
    r.click(SETTINGS, TB)
    program(r, 1.5)
    r.click(104, 8)
    r.still()
    r.wait(1)
    r.mark("editor")
    for _ in range(3):
        r.click(242, 52, 0.3)                   # the next part
    r.still()
    r.mark("part")
    r.click(188, 8)
    r.still()
    r.wait(1)
    r.mark("pointer")


def language(r, d):
    r.click(SETTINGS, TB)
    program(r, 1.5)
    r.click(*SYSTEM)
    r.still()
    r.click(216, 8)
    r.still()
    r.wait(1)
    r.mark("language")


def writing(r, d):
    d.side("b")
    r.wait(0.5)
    r.mark("start")
    d.open(4)
    program(r)
    r.mark("geowrite")
    r.type("Hello from GeoUltra. ")
    r.still(1.3)
    r.mark("typed")
    r.drag(2, 42, 110, 42)
    r.still(1)
    r.mark("selected")
    r.cbm("c")
    r.still(1)
    r.mark("copied")
    r.tasks()
    r.wait(1)
    r.mark("tasks")
    r.key(17)
    r.wait(0.4)
    r.key(13)
    r.change(20, 1.5)
    r.mark("newtask")
    menu(r, MENU_CLIP)
    r.wait(0.5)
    r.mark("clipmenu")
    r.click(MENU_CLIP, 21, 0.3)
    r.still(1)
    r.wait(1)
    r.mark("clipboard")
    r.key(13)
    r.still(1)
    r.mark("closed")
    d.side("b")
    d.open(2)
    program(r)
    r.mark("geopaint")
    r.tasks()
    r.wait(1)
    r.mark("tasks2")
    r.key(0x10)
    r.wait(0.6)
    r.key(13)
    r.change(20, 1.5)
    r.wait(1)
    r.mark("again")


def painting(r, d):
    d.side("b")
    r.mark("start")
    d.open(2)
    program(r)
    r.mark("geopaint")
    r.click(232, 171)                           # yellow
    r.click(32, 120)                            # a filled ellipse
    r.click(70, 45)
    r.move(130, 110)
    r.click(130, 110)
    r.still()
    r.mark("ellipse")


def hibernate(r, d):
    d.side("b")
    d.open(3)
    program(r)
    r.mark("letter")
    r.tasks()
    r.wait(0.8)
    for _ in range(3):
        r.key(17, 0.25)
    r.mark("list")
    r.key(13)
    r.change(30, 3)
    r.wait(1)
    r.mark("saved")
    r.reboot()
    r.change(40, 5)
    r.mark("back")
    r.type("Written after the switch. ")
    r.still(1)
    r.mark("goes on")


def printing(r, d):
    r.click(SETTINGS, TB)
    program(r, 1.5)
    r.click(*PRINTING_)
    r.still()
    r.wait(0.5)
    r.mark("settings")
    r.click(212, 33)                            # PDF A4
    r.still()
    r.mark("pdf")
    r.click(*OK)
    program(r, 1.5)
    r.mark("desktop")
    d.side("b")
    d.open(1)
    program(r)
    r.mark("brochure")
    menu(r, MENU_FILE)
    r.wait(0.5)
    r.mark("filemenu")
    r.click(MENU_FILE, 14 + 14 * PRINT + 7, 0.3)
    r.still(1)
    r.wait(0.5)
    r.mark("dialog")
    r.key(13)
    r.change(20, 1.5)
    r.mark("sent")
    r.wait(8)
    r.change(120, 6)
    r.mark("printed")
    menu(r, MENU_FILE, (50, PRINT + 1))
    r.click(50, 14 + 14 * (PRINT + 1) + 7)                # quit
    r.change(20, 2)
    r.mark("back")
    r.wait(12)
    r.mark("queue")


def postscript(r, d):
    d.side("b")
    d.select(1)
    r.menu2()
    r.wait(0.5)
    r.move(150, 51)                             # make PostScript
    r.wait(0.5)
    r.mark("menu")
    r.click(150, 51)
    program(r, 2)
    r.wait(0.5)
    r.mark("box")
    r.key(13)
    r.change(120, 6)
    r.mark("done")
    r.wait(45)                                  # (all four pages written: prints() fetches the file)
    r.mark("after")


def fonts(r, d):
    d.side("c")
    r.wait(1)
    r.mark("fonts")
    d.side("b")
    d.open(3)
    program(r)
    r.mark("letter")
    menu(r, 138)
    r.wait(1)
    r.mark("fontmenu")


def shell(r, d):
    r.click(GUSH, TB)
    program(r, 1.5)
    r.mark("gush")
    for n, line in enumerate(("ls /b", "cd /a/Writing", "ls -l", "cat /usb0/GEOULTRA/documents/notes.txt", "for F in a b e; do echo drive $F; done", "turbo", "help")):
        r.type(line + "\n")
        r.still(1.2)
        r.mark("line%d" % n)


def net(r, d, n):
    r.wait(0.5)
    r.click(30, 73)
    r.still()
    r.wait(1)
    r.mark("programs")
    d.open(n)
    r.move(312, 190)
    program(r, 3.5)
    r.mark("started")


def page(r, address, name, *views):
    """A page typed (C= O) and come with its pictures; then VIEWS: (presses of space, mark)."""
    r.cbm("o")
    r.still(1)
    r.type(address + "\n")
    r.change(60, 7)
    r.mark(name)
    for presses, mark in views:
        for _ in range(presses):
            r.key(32)
            r.still(1.5)
            r.wait(0.7)
        r.mark(mark)


def gulliver(r, d):
    net(r, d, 1)
    r.click(60, 117)                            # All favourites
    program(r, 2)
    r.move(300, 190)
    r.mark("favourites")
    page(r, "https://idreamtin8bits.com/blogs/newyear2027", "post")
    r.click(18, 36)                             # [picture]: this one alone
    r.change(30, 5)
    r.mark("picture")
    r.move(300, 190)
    page(r, "https://commodore.net/computer", "commodore")
    menu(r, 38, (60, 5))                        # page > always show pictures
    r.wait(0.5)
    r.mark("always")
    r.click(60, 14 + 14 * 5 + 7)
    r.change(40, 7)
    r.move(300, 190)
    r.mark("pictures")
    for n in range(4):
        r.key(32)
        r.change(25, 5)
        r.mark("down%d" % n)
    page(r, "https://ultimate64.com", "ultimate")
    for n in range(3):
        r.key(32)
        r.change(25, 5)
        r.mark("u%d" % n)


def guru(r, d):
    net(r, d, 2)
    r.wait(1)
    r.key("2")
    r.still(1.5)
    r.mark("boards")
    r.key("1")                                  # .. back to all
    r.still(1)
    r.key(0x10)                                 # up: the first line
    r.still(1)
    r.mark("back")
    r.key("1")
    program(r, 3.5)
    r.mark("call")
    r.key(32)
    program(r, 3)
    r.mark("menu")
    r.key("n")
    program(r, 3)
    r.mark("news")


def board(digit, group="4", keys=()):
    """A call to one of the address book's boards: DIGIT in GROUP (2 PETSCII, 4 ANSI), then KEYS. Not for a video: boards that show the
    caller's address or its provider's name (2027-01-02: The Pharcyde, The Bottomless Abyss)."""
    def run(r, d):
        net(r, d, 2)
        r.wait(1)
        r.key(group)
        r.still(1.5)
        r.mark("boards")
        r.key(digit)
        for n in range(max(6, len(keys))):
            r.wait(5 if not keys else 9)
            r.mark("call%d" % n)
            if n < len(keys):
                r.key(keys[n])
    return run


def translated(r, d):
    d.side("a")
    menu(r, MENU_FILE)
    r.wait(1.5)
    r.mark("menu")


TAKE = {f.__name__: dict(run=f) for f in (views, mounting, panes, themes, language, writing, painting, hibernate, printing, postscript,
                                          fonts, shell, gulliver, guru)}
TAKE["panes"]["more"] = "[desktop]\npane2=/usb0/GEOULTRA/documents\n"
for _code in ("nl", "fr", "de", "sv"):
    TAKE["in-" + _code] = dict(run=translated, more="language=%s\n" % _code)
TAKE["fonts"].update(mounts="ABC", more="diskfonts=hide\n")
for _name, _digit in (("acid", "2"), ("fluph", "4"), ("xibalba", "5")):
    TAKE["ansi-" + _name] = dict(run=board(_digit))
TAKE["petscii-word"] = dict(run=board("3", "2", (29, 13, 13)))
TAKE["first"] = dict(run=start, boot=True, mounts=None)
TAKE["start"] = dict(run=start, boot=True)


def main():
    names = sys.argv[1:] or list(TAKE)
    gateway = ""
    if "gulliver" in names:                     # the Companion's own, for https pages and pictures
        from companion import webgate           # (on WSL the gateway runs in Windows' own Python, for the U64
        try:                                    # does not reach a port of WSL: webgate.Gate() on its port there)
            urllib.request.urlopen("http://127.0.0.1:%d/" % webgate.PORT, timeout=10).close()
        except urllib.error.HTTPError:
            pass                                # (it answers)
        except OSError:
            webgate.Gate()
        gateway = "%s:%d" % (webgate.own_address(u64rec.U64().ip), webgate.PORT)
    with u64rec.Session(os.path.join(BUILD, "geoultra64.crt"), tree(gateway)) as s:
        own = s.files.get(u64rec.OWN + "/SETTINGS.INI").decode("latin1")
        serial = "".join(x.strip() + "\n" for x in own.splitlines() if x.startswith("serial="))
        for n in names:
            t = dict(TAKE[n])
            run = t.pop("run")
            print("==", n, flush=True)
            files = ini(serial, t.pop("mounts", "AB"), t.pop("more", ""))
            try:
                r = s.part(os.path.join(TAKES, n), files, **t)
            except (OSError, RuntimeError) as e:    # (the network now and then)
                print("again:", repr(e), flush=True)
                r = s.part(os.path.join(TAKES, n), files, **t)
            try:
                run(r, Desk(r))
                r.wait(1)
            except Exception as e:              # the other takes go on
                print("FAILED", n, repr(e), traceback.format_exc()[-900:], flush=True)
                r.png("failed")
            finally:
                r.close()
            sheet(os.path.join(TAKES, n))
            if n in ("printing", "postscript"):
                s.prints(os.path.join(ROOT, "build", "video", "prints"))


def sheet(folder):
    from PIL import Image, ImageDraw
    pics = sorted((n for n in os.listdir(folder) if n.endswith(".png") and n != "sheet.png"),
                  key=lambda n: os.path.getmtime(os.path.join(folder, n)))
    im = Image.new("RGB", (4 * 650, (len(pics) + 3) // 4 * 418))
    d = ImageDraw.Draw(im)
    for i, n in enumerate(pics):
        x, y = i % 4 * 650, i // 4 * 418
        im.paste(Image.open(os.path.join(folder, n)), (x, y + 16))
        d.text((x + 4, y + 2), n, fill="white")
    im.save(os.path.join(folder, "sheet.png"))


if __name__ == "__main__":
    main()
