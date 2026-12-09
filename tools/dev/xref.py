#!/usr/bin/env python3
"""xref.py - a cross-reference of GeoUltra's assembler symbols.

    tools/dev/xref.py [OUT]          (make xref; default build/xref.txt)

One line per symbol defined in src/ (labels, .proc names, constants):

    KeyPost  =$9A0A kernal64  src/kernal/keyboard.s:212 [DRVEXT]  calls 1: src/kernal/keyboard.s:150

- the address from each linked program's label file (build/kernal64.lbl,
  build/psw/psw.lbl, build/gush/gush.lbl, build/desktop/desktop.lbl,
  build/settings/settings.lbl; overlay modules share run addresses, so a
  symbol can have several programs or none: constants have none);
- where it is defined, with the segment in force there (the last
  .segment before it in that file);
- its callers: every jsr/jmp/branch naming it (at most 12 shown, then the
  count); "refs N" counts the other lines naming it (lda #<X, .word X ...).
Local (@x) and unnamed (:) labels are left out. For reading by people and
by Claude instead of searching the whole source. Own code.
"""
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LBL = {"kernal64": "build/kernal64.lbl", "psw": "build/psw/psw.lbl",
       "gush": "build/gush/gush.lbl", "desktop": "build/desktop/desktop.lbl",
       "settings": "build/settings/settings.lbl"}
OPS = r"(?:jsr|jmp|bcc|bcs|beq|bne|bmi|bpl|bvc|bvs|bra)"
DEF_LABEL = re.compile(r"^([A-Za-z_][\w]*):")
DEF_PROC = re.compile(r"^\s*\.proc\s+([A-Za-z_]\w*)", re.I)
DEF_CONST = re.compile(r"^([A-Za-z_]\w*)\s*:?=\s*[^=]")
SEGMENT = re.compile(r'^\s*\.segment\s+"([^"]+)"', re.I)
CALL = re.compile(r"^\s*(?:[A-Za-z_@]\w*:)?\s*" + OPS + r"\s+\(?([A-Za-z_]\w*)", re.I)
WORD = re.compile(r"[A-Za-z_]\w*")
MAXCALLS = 12


def addresses():
    out = defaultdict(list)
    for prog, path in LBL.items():
        path = os.path.join(ROOT, path)
        if not os.path.exists(path):
            continue
        for line in open(path):
            p = line.split()
            if len(p) == 3:
                v = (prog, int(p[1], 16))
                if v not in out[p[2].lstrip(".")]:
                    out[p[2].lstrip(".")].append(v)
    return out


def sources():
    for d, _, files in os.walk(os.path.join(ROOT, "src")):
        for f in sorted(files):
            if f.endswith((".s", ".inc")):
                yield os.path.join(d, f)


def code(line):
    """The line without its comment (a ; outside quotes)."""
    q = False
    for i, c in enumerate(line):
        if c == '"':
            q = not q
        elif c == ";" and not q:
            return line[:i]
    return line


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "xref.txt")
    defs = defaultdict(list)            # name -> [(file:line, segment, kind)]
    calls = defaultdict(list)           # name -> [file:line]
    refs = defaultdict(int)
    for path in sources():
        rel = os.path.relpath(path, ROOT)
        seg = "-"
        for n, raw in enumerate(open(path, errors="replace"), 1):
            line = code(raw.rstrip("\n"))
            m = SEGMENT.match(line)
            if m:
                seg = m.group(1)
                continue
            where = "%s:%d" % (rel, n)
            d = None
            m = DEF_LABEL.match(line) or DEF_PROC.match(line)
            if m:
                d = (m.group(1), "label")
            else:
                m = DEF_CONST.match(line)
                if m:
                    d = (m.group(1), "const")
            if d:
                defs[d[0]].append((where, seg, d[1]))
            m = CALL.match(line)
            called = m.group(1) if m else None
            if called:
                calls[called].append(where)
            body = line[len(d[0]) + 1:] if d else line
            for w in set(WORD.findall(body)):
                if w != called:
                    refs[w] += 1
    addr = addresses()
    lines = []
    for name in sorted(defs, key=str.lower):
        a = " ".join("=$%04X %s" % (v, p) for p, v in addr.get(name, []))
        dl = " ".join("%s [%s]" % (w, s) if k == "label" else w for w, s, k in defs[name])
        c = calls.get(name, [])
        cs = ""
        if c:
            cs = "  calls %d: %s" % (len(c), " ".join(c[:MAXCALLS]) + (" ..." if len(c) > MAXCALLS else ""))
        r = refs.get(name, 0)
        lines.append("%s  %s%s%s%s" % (name, a + "  " if a else "", dl, cs, "  refs %d" % r if r else ""))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write("# GeoUltra symbol cross-reference (tools/dev/xref.py; generated, not committed)\n")
        f.write("# name  =address program  defined at [segment]  calls N: callers  refs N\n")
        f.write("\n".join(lines) + "\n")
    print("xref: %d symbols -> %s" % (len(lines), os.path.relpath(out, ROOT)))


if __name__ == "__main__":
    main()
