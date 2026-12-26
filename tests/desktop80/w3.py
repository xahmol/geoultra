#!/usr/bin/env python3
"""The mouse wheel (#69; docs/design/WHEEL.md) on GeoUltra128 in x128, 40 or
80 columns, port 1's lines set by the test: a folder of 40 files on drive A;
the list, the icon view and two panes: a click down moves the rows by one row,
the cursor stays, a click up brings the picture back.
Usage: tests/desktop80/w3.py 40|80 [folder for pictures]
"""
import os
import subprocess
import sys

from t1 import Tasks, start128
from w1 import APP, PANES, RETURN, ROOT, VAR

sys.path[:0] = [os.path.join(ROOT, "tools", "dev", "harness"), os.path.join(ROOT, "tests", "gush")]
import harness                                              # noqa: E402
from gushvice import C1541                                  # noqa: E402

OUT = os.path.join(ROOT, "build", "harness", "wheel128")
UP, DOWN, MOUSE2 = 0x04, 0x08, 0xC0E6
KEY_DOWN = 17


def reu(tag):
    """The system's REU image with a D81 of 40 files on drive A."""
    os.makedirs(OUT, exist_ok=True)
    disk, one = os.path.join(OUT, "files%s.d81" % tag), os.path.join(OUT, "one%s" % tag)
    open(one, "w").write("x\n")
    cmd = [C1541, "-format", "wheel,wh", "d81", disk]
    for i in range(40):
        cmd += ["-write", one, "w%02d,s" % i]
    subprocess.run(cmd, capture_output=True, check=True)
    image, ram = open(disk, "rb").read(), bytearray(open(os.path.join(ROOT, "build", "system128.reu"), "rb").read())
    ram[0x010100:0x010105] = b"GUMT\x01"
    ram[0x010120:0x010124] = bytes([3, harness.DRIVE_BANK, 0, 0])
    ram[harness.DRIVE_BANK << 16:(harness.DRIVE_BANK << 16) + len(image)] = image
    path = os.path.join(OUT, "reu%s.bin" % tag)
    open(path, "wb").write(ram)
    return path


def main():
    columns = int(sys.argv.pop(1))
    options = ["-VDC64KB", "-reuimage", reu("-%d" % columns)]
    with start128.system128(options=options, columns=columns) as v:
        d = Tasks(v, columns)
        d.at_mainloop()
        # the simulated port only now: its low lines at the start are a held C=
        v.resource_set("JoyPort1Device", 37)
        v.joyport_set(0, 0xFF)
        d.picture()
        d.key(RETURN, 4)                                    # /a

        def state():
            return tuple(int.from_bytes(bytes(v.mem_get(d.lbl[n], d.lbl[n] + 1, APP)), "little")
                         for n in ("top", "cur"))

        def wheel(line):
            for value in (0xFF - line, 0xFF):
                v.joyport_set(0, value)
                d.on(1)
        def edge(pic):
            """Without column 0 (40 columns, two panes: the cursor's dotted
            frame starts on the edge's line, whose dot each drawing changes)."""
            w = 640 if d.wide else 320
            return b"".join(b"\0" + pic[n + 1:n + w] for n in range(0, len(pic), w))
        d.check("%d: /a, 40 files or more" % columns, (d.text("path"), d.byte("count") >= 40), ("/a", True))
        if d.wide:                                          # (#137; 40 columns: tests/desktop/d69.py)
            pic, rows = d.picture(), range(d.byte("topY"), d.byte("bottom"))
            for name, x in (("left", 1), ("right", 2 * d.byte("sideW") - 1)):
                d.check("80: the sidebar's %s line whole, in the ink" % name,
                        {pic[y * 640 + x] for y in rows}, {pic[100 * 640 + 2 * d.byte("sideW") - 1]})
        for name, act in (("list", None), ("icons", lambda: d.call("View", [0xA9, 1], 4)),
                          ("two panes", lambda: (d.call("View", [0xA9, 0], 4), d.key(PANES, 4)))):
            if act:
                act()
            before, (top, cur), step = d.picture(), state(), d.byte("step")
            wheel(DOWN)
            after = d.picture()
            d.save("w3-" + name.replace(" ", "-")) if d.wide else None
            d.check("%d: %s: a row on, the cursor as it was" % (columns, name),
                    (state(), after != before, step > 1), ((top + step, cur), True, name == "icons"))
            wheel(UP)
            d.check("%d: %s: back, the picture as before" % (columns, name),
                    (state(), d.same(edge(before), edge(d.picture()))), ((top, cur), None))
        wheel(UP)
        d.check("%d: at the top it stays, no click left over" % columns,
                (state()[0], v.mem_get(MOUSE2, MOUSE2, APP)[0] & 0x0C), (0, 0))
    print("w3: all passed" if d.ok else "w3: FAILED")
    sys.exit(0 if d.ok else 1)


if __name__ == "__main__":
    main()
