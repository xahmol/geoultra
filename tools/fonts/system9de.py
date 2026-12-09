# GeoUltra system font, German (#32): system9.py with the German letters
# in the DIN 66003 places, for German GEOS programs (Settings > System >
# Programs: German). The glyphs are GeoUltra's own design, drawn for this
# project; the advance widths of the changed characters are German GEOS
# 64 2.0's (Markt & Technik), measured from its running kernal in VICE
# (2026-12-09), so that German programs lay out the same: @ = paragraph
# sign, [ \ ] = A O U umlaut, { | } = a o u umlaut, ~ = sharp s, and z one
# column narrower. Only the numbers were measured; no glyph data was
# taken. Every other character is system9.py's.

import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "system9", os.path.join(os.path.dirname(os.path.abspath(__file__)), "system9.py"))
en = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(en)

HEIGHT = en.HEIGHT
BASELINE = en.BASELINE
SET_WIDTH = 61      # German GEOS 2.0's (484 pixels of characters)

GERMAN_WIDTHS = {'@': 6, '[': 6, '\\': 6, ']': 5, 'z': 5, '{': 5, '|': 6, '}': 5, '~': 5}

WIDTHS = list(en.WIDTHS)
for _c, _w in GERMAN_WIDTHS.items():
    WIDTHS[ord(_c) - 32] = _w

rows, same, merge = en.rows, en.same, en.merge

GLYPHS = dict(en.GLYPHS)
GLYPHS.update({
    # paragraph sign
    '@': rows(".###", "#...", ".##.", "#..#", ".##.", "...#", "###."),
    # capitals: the dots on row 0, the letter on rows 1-6
    '[': merge(rows(".#.#.", ".###."), same("#...#", 2, 3), {4: "#####"}, same("#...#", 5, 6)),
    '\\': merge(rows(".#.#.", ".###."), same("#...#", 2, 5), {6: ".###."}),
    ']': merge({0: "#..#"}, same("#..#", 2, 5), {6: ".##."}),
    # small letters: the dots on row 0, the letter at x-height (rows 2-6)
    'z': rows("####", "..#.", ".#..", "#...", "####", start=2),
    '{': merge({0: "#..#"}, rows(".##.", "...#", ".###", "#..#", ".###", start=2)),
    '|': merge({0: ".#.#."}, {2: ".###."}, same("#...#", 3, 5), {6: ".###."}),
    '}': merge({0: "#..#"}, same("#..#", 2, 5), {6: ".###"}),
    # sharp s, with a descender
    '~': rows(".##.", "#..#", "#.#.", "#..#", "#..#", "#..#", "#.#.", "#..."),
})
