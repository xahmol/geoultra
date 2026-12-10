#!/usr/bin/env python3
"""mkpswprolog.py - GU PostScript's prolog record and national-font table
from tools/gwps.py, so that the C64 writer (src/psw) and gwtool ps write
the same PostScript (tests/print/psc64.py compares them byte for byte).

    mkpswprolog.py PROLOG.bin NATIONAL.inc

PROLOG.bin: gwps.PROLOG's lines (the procedures and the national
vectors), each ending in a line feed, then a zero byte: psw's record 1,
read into its font buffer and written at the start of every file
(emit.s Prolog). After it, per language of gwps.KEYWORD_ORDER (GEOS's
nationality order): the date's form (0: "December 10, 2026", 12-hour
time with AM/PM; 1: "10. Dezember 2026", 24-hour time), the header and
footer keywords for the date, the time and the page, then the twelve
month names, each ending in a zero byte (keyword.s, #39). NATIONAL.inc: gwps.NATIONAL as ca65 tables for
realtext.s (NAT_N; per entry, entry 0 the LaserWriter fonts themselves:
the family offset NatOffLo/Hi and the suffix NatSufLo/Hi). A language
pack adds its entry to gwps.NATIONAL (#32).

Written 2026 by Xander Mol for GeoUltra (own code).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import gwps  # noqa: E402

RECORD_MAX = 0x1B40             # psw.inc FONT_MAX: the record's room


def main(argv):
    if len(argv) != 3:
        sys.exit(__doc__.strip().split("\n\n")[1].strip())
    text = ("\n".join(gwps.PROLOG) + "\n").encode("ascii") + b"\0"
    for lang in gwps.KEYWORD_ORDER:
        date, time, page, months = gwps.KEYWORDS[lang]
        text += bytes([1 if lang == "de" else 0])
        text += b"".join(w + b"\0" for w in (date, time, page))
        text += b"".join(m.encode("ascii") + b"\0" for m in months)
    if len(text) > RECORD_MAX:
        sys.exit("mkpswprolog.py: the prolog (%d bytes) is over psw's FONT_MAX" % len(text))
    open(argv[1], "wb").write(text)
    entries = sorted(gwps.NATIONAL.items(), key=lambda kv: kv[1][0])
    lines = ["; Made by tools/dev/mkpswprolog.py from tools/gwps.py NATIONAL: do not edit.",
             "NAT_N = %d" % len(entries),
             "NatOffLo: .byte 0" + "".join(", <%d" % off for _, (off, _) in entries),
             "NatOffHi: .byte 0" + "".join(", >%d" % off for _, (off, _) in entries),
             "NatSufLo: .byte 0" + "".join(", <NatS%d" % i for i in range(1, len(entries) + 1)),
             "NatSufHi: .byte 0" + "".join(", >NatS%d" % i for i in range(1, len(entries) + 1))]
    for i, (suffix, _) in enumerate(entries, 1):
        lines.append('NatS%d: .byte "%s", 0' % (i, suffix))
    open(argv[2], "w").write("\n".join(lines) + "\n")
    print("%s: %d bytes; %s: %d national entries" % (argv[1], len(text), argv[2], len(entries)))


if __name__ == "__main__":
    main(sys.argv)
