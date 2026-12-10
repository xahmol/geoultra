#!/usr/bin/env python3
"""tools/gwgen.py's charset = "de" (#32) without VICE: a German document
stores its letters as German GEOS does (DIN 66003: { | } ~ [ \\ ] @ for
ä ö ü ß Ä Ö Ü §), in the text, the file name and the info text; with the
charset, the ASCII characters of those places are refused; without it,
the text stays as written.
Usage: tests/tools/gwgen_test.py
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GWGEN = os.path.join(ROOT, "tools", "gwgen.py")
B = 254

ok = True


def check(title, got, want):
    global ok
    good = got == want
    ok = ok and good
    print("%s %s: %s" % ("pass" if good else "FAIL", title, got if good else "%s, expected %s" % (got, want)))


def make(d, toml):
    """gwgen on TOML in folder D: (return code, stderr, the CVT's bytes or
    b"", the CVT's file name or None)."""
    src = os.path.join(d, "doc.toml")
    out = os.path.join(d, "out")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    open(src, "w", encoding="utf-8").write(toml)
    r = subprocess.run([sys.executable, GWGEN, src, out], capture_output=True, text=True)
    cvts = os.listdir(out)
    data = open(os.path.join(out, cvts[0]), "rb").read() if cvts else b""
    return r.returncode, r.stderr, data, (cvts[0] if cvts else None)


def main():
    with tempfile.TemporaryDirectory() as d:
        rc, err, c, name = make(d, '[document]\nname = "Grüße"\nfont = "GU Serif GE"\ncharset = "de"\n'
                                   'info = "Für Jürgen"\n\n[[block]]\ntext = "Grüße, Straße: ÄÖÜ äöü § 1"\n')
        check("charset de: made", (rc, err), (0, ""))
        check("charset de: the text in the DIN 66003 places", b"Gr}~e, Stra~e: [\\] {|} @ 1" in c, True)
        check("charset de: the file name", name, "Gr}~e.cvt")
        check("charset de: the directory entry's name", c[3:3 + 5], b"Gr}~e")
        hdr = c[B:2 * B]
        check("charset de: the info text", b"F}r J}rgen" in hdr, True)
        check("charset de: GU Serif GE's ID (427) in the text's font card",
              bytes([0x17, (427 << 6 | 12) & 0xFF, (427 << 6 | 12) >> 8]) in c, True)
        rc, err, c, _ = make(d, '[document]\nname = "x"\ncharset = "de"\n\n[[block]]\ntext = "a[1]"\n')
        check("charset de: [ refused (it is Ä there)", (rc != 0, "another meaning" in err, c), (True, True, b""))
        rc, err, c, _ = make(d, '[document]\nname = "x"\ncharset = "fr"\n\n[[block]]\ntext = "a"\n')
        check("an unknown charset refused", (rc != 0, "charset" in err), (True, True))
        rc, err, c, _ = make(d, '[document]\nname = "x"\n\n[[block]]\ntext = "a[1] {b}"\n')
        check("no charset: [ and { as written", (rc, b"a[1] {b}" in c), (0, True))
    print("gwgen_test: %s" % ("all passed" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
