#!/usr/bin/env python3
"""GeoUltra128's desktop in 80 columns, in a language: the view menu and its
submenus as wide as their texts, which are on the screen dot for dot (Werner
Weicht on forum64, 2027-01-02: "Informat" for "Informationsfeld", a menu kept
its old width when its right edge came past 256; and "GEOS classic" close to
the edge). Screens: build/uci/menus80-<language>-<menu>.png.
Usage: tests/uci/menus80.py LANGUAGE
"""
import os
import shutil
import sys

import vicestick                                                # (its paths, for the others)

ROOT = vicestick.ROOT
sys.path[:0] = [os.path.join(ROOT, "tools", "dev"), os.path.join(ROOT, "tools", "fonts"), os.path.join(ROOT, "tools")]
import gwps  # noqa: E402
import mkfonts128  # noqa: E402
import t1  # noqa: E402
import w1  # noqa: E402
from example import h1  # noqa: E402

MENU_NUMBER = 0x84B7
SUBS = ("themeMenu", "viewsMenu", "clockMenu", "toolbarMenu")
AFTER = 8                                                       # dots between a text and the edge


def drawn(font, text):
    """The dots of a text, column by column."""
    cols = []
    for c in text:
        w, rows, _ = font.cell(c, 0)
        cols += [[r[x] for r in rows] for x in range(w)]
    return cols


def main():
    lang = sys.argv[1]
    root = vicestick.stick("menus80-" + lang)
    path = os.path.join(root, "Usb0", "GEOULTRA128")
    os.makedirs(os.path.join(path, "lang"))
    pack = os.path.join(ROOT, "build", "packs128", lang + ".gul")
    if os.path.exists(pack):
        shutil.copy(pack, os.path.join(path, "lang"))
    with open(os.path.join(path, "SETTINGS.INI"), "w", newline="") as f:
        f.write("[geoultra]\r\nformat=1\r\n[system]\r\nversion=%s\r\nlanguage=%s\r\n" % (vicestick.version(), lang))
    vicestick.use128()
    h1.PORT = 7200 + ["en", "de", "nl", "es", "it", "sv", "fr", "da", "no", "fi", "pl"].index(lang)
    font = gwps.Font(mkfonts128.font("w", lang, 0))
    with h1.start(root, 80) as v:
        d = t1.Tasks(v, 80)
        d.check("%s: the desktop" % lang, h1.desktop(d), True)
        d.on(2)

        def table(name):
            at = d.lbl[name]
            b = bytes(v.mem_get(at, at + 6, t1.APP))
            return b[0], b[1], b[2] | b[3] << 8, b[4] | b[5] << 8, b[6] & 31, at + 7

        def texts(n, at):
            for i in range(n):
                p = int.from_bytes(bytes(v.mem_get(at + 5 * i, at + 5 * i + 1, t1.APP)), "little")
                yield bytes(v.mem_get(p, p + 40, t1.APP)).split(b"\0")[0]

        def look(name):
            top, bottom, left, right, n, at = table(name)
            w1.screen128.save_png(v.screen_pixels(vdc=True), os.path.join(ROOT, "build", "uci", "menus80-%s-%s.png" % (lang, name)), True)
            w, h, pix = v.screen_pixels(vdc=True)
            mx, my = int.from_bytes(v.mem_get(0x3A, 0x3B, t1.VAR), "little"), v.mem_get(0x3C, 0x3C, t1.VAR)[0]
            row = lambda y: pix[(w1.TOP + y) * w + w1.LEFT:(w1.TOP + y) * w + w1.LEFT + 640]  # noqa: E731
            for i, text in enumerate(texts(n, at)):
                cols = drawn(font, text)
                room = right - left - 4 - len(cols)
                ground = row(top + 14 * i + 1)[right - 2]
                lines = [row(top + 14 * i + 3 + r) for r in range(9)]
                # (the kernal puts the pointer on the first item: not compared there)
                got = [[cols[x][r] if -3 <= left + 4 + x - mx <= 26 and -3 <= top + 14 * i + 3 + r - my <= 22
                        else int(lines[r][left + 4 + x] != ground) for r in range(9)] for x in range(len(cols))]
                d.check("%s: %s, \"%s\": whole, %d dots after it" % (lang, name, text.decode("latin1"), room),
                        (got == cols, room >= AFTER), (True, True))

        before = d.picture()
        for i, name in enumerate(SUBS):
            top, _, left, _, _, _ = table("viewMenu")
            d.mouse(left + 8, 6, s=2)
            d.mouse(left + 12, top + 14 * i + 7, s=2)
            d.check("%s: %s open" % (lang, name), v.mem_get(MENU_NUMBER, MENU_NUMBER, t1.APP)[0], 2)
            d.check("%s: %s beside its menu" % (lang, name), table(name)[2], table("viewMenu")[3] - 19)
            look(name)
            d.move(620, 190)                                    # (off the menus: they close)
            d.on(2)
            after = d.picture()
            other = [n for n in range(len(before)) if before[n] != after[n]]
            d.check("%s: %s closed, the picture as it was (line, dot)" % (lang, name), divmod(other[0], 640) if other else None, None)
        d.check("%s: closed" % lang, v.mem_get(MENU_NUMBER, MENU_NUMBER, t1.APP)[0], 0)
        print("all pass" if d.ok else "FAILED")
    sys.exit(0 if d.ok else 1)


if __name__ == "__main__":
    main()
