; Keyboard tables (keyboard.s, locale.s): what each key of the C64's matrix
; gives, unshifted and shifted (64 bytes each, by matrix position: column
; select bit, then row), and the C= keys' list (KEYS_N codes, then the
; characters they become). 0: no key.
; English: as GEOS 2.0 (US); German: as German GEOS 64 2.0 (Markt &
; Technik): QWERTZ, the umlauts in the DIN 66003 places | { } ~ \ [ ]
; (o a u sz, the capitals) and @ for the paragraph sign.
; Behaviour from GEOS 2.0 and German GEOS 2.0, read from their running
; kernals in VICE (the tables compared byte for byte by
; tests/kernal/keys.py and tests/kernal/keysde.py); the tables are written
; here from that behaviour (docs/reference/GEOS_REFERENCE.md, keyboard).

.macro KEYS_ENGLISH
        .byte KEY_DELETE, CR, KEY_RIGHT, KEY_F7, KEY_F1, KEY_F3, KEY_F5, KEY_DOWN
        .byte "3wa4zse", 0
        .byte "5rd6cftx"
        .byte "7yg8bhuv"
        .byte "9ij0mkon"
        .byte "+pl-.:@,"
        .byte KEY_BPS, "*;", KEY_HOME, 0, "=^/"
        .byte "1", KEY_LARROW, 0, "2 ", 0, "q", KEY_STOP
        ; shifted
        .byte KEY_INSERT, CR, KEY_LEFT, KEY_F8, KEY_F2, KEY_F4, KEY_F6, KEY_UP
        .byte "#WA$ZSE", 0
        .byte "%RD&CFTX"
        .byte "'YG(BHUV"
        .byte ")IJ0MKON"
        .byte "+PL->[@<"
        .byte KEY_BPS, "*]", KEY_CLEAR, 0, "=^?"
        .byte "!", KEY_LARROW, 0, $22, " ", 0, "Q", KEY_RUN
.endmacro

.macro KEYS_GERMAN
        .byte KEY_DELETE, CR, KEY_RIGHT, KEY_F7, KEY_F1, KEY_F3, KEY_F5, KEY_DOWN
        .byte "3wa4yse", 0              ; (Y and Z swapped)
        .byte "5rd6cftx"
        .byte "7zg8bhuv"
        .byte "9ij0mkon"
        .byte "~pl", $27, ".|}", ","    ; + sz, - ', : o, @ u
        .byte 0, "+{", KEY_HOME, 0, "#", 0, "-" ; pound none, * +, ; a, = #, up none, / -
        .byte "1", KEY_LARROW, 0, "2 ", 0, "q", KEY_STOP
        ; shifted
        .byte KEY_INSERT, CR, KEY_LEFT, KEY_F8, KEY_F2, KEY_F4, KEY_F6, KEY_UP
        .byte "@WA$YSE", 0              ; 3 paragraph sign
        .byte "%RD&CFTX"
        .byte "/ZG(BHUV"                ; 7 /
        .byte ")IJ=MKON"                ; 0 =
        .byte "?PL`:", $5C, "];"        ; + ?, - `, . :, : O, @ U, , ;
        .byte "^*[", KEY_CLEAR, 0, $27, 0, "_" ; pound ^, ; A, = ', / _
        .byte "!", KEY_LARROW, 0, $22, " ", 0, "Q", KEY_RUN
.endmacro

KEYS_N          = 9             ; the C= list's length (the longest, English)

; C= with these (the unshifted keys : ; up arrow - / * @, and SHIFT : ;),
; then what they become.
.macro CBM_ENGLISH
        .byte SHORTCUT | '[', SHORTCUT | ']', SHORTCUT | '^', SHORTCUT | '-'
        .byte SHORTCUT | '/', SHORTCUT | '*', SHORTCUT | '@', SHORTCUT | ':'
        .byte SHORTCUT | ';'
        .byte "{}|_", $5C, "~`{}"       ; ($5C: backslash)
.endmacro

; German GEOS: three (C= + SHIFT , . -), the rest unused (0 never
; matches: a C= code has bit 7 set).
.macro CBM_GERMAN
        .byte SHORTCUT | ';', SHORTCUT | ':', SHORTCUT | '`', 0, 0, 0, 0, 0, 0
        .byte "<>^", 0, 0, 0, 0, 0, 0
.endmacro
