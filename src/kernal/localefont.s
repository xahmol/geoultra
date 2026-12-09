; The German system font (#32) as two data modules, 141 and 142 (no code:
; locale.s fetches them from the REU straight over the resident font,
; SystemFont). Built by tools/mkfont.py from tools/fonts/system9de.py.

        .export FONT_DE_SIZE

        .segment "OVL141"
FontDe1:
        .incbin "sysfont_de.bin", 0, $1F0

        .segment "OVL142"
FontDe2:
        .incbin "sysfont_de.bin", $1F0
FontDe2End:

FONT_DE_SIZE = $1F0 + (FontDe2End - FontDe2)
