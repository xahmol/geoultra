; Locale: the character set of programs (module 140; #32). German GEOS
; changes its kernal's keyboard (QWERTZ, the umlauts in the DIN 66003
; places) and its system font; GeoUltra keeps the English tables resident
; (keyboard.s) and copies the German ones over them at a fresh start when
; SETTINGS.INI has [system] charset=de (nationality = 1, mount.s), and
; back to English for gush, which always works with the English set.
; Tables: keytabs.inc. Own code.
;
; Entries: 0 German (the cold start, init.s), 3 English, 6 FE_KEYS
; (engine.s): r2L = 0 the English tables, else those of the setting
; (nationality). X = 0. A, Y destroyed.

        .include "geos.inc"
        .include "engine.inc"
        .include "keytabs.inc"

        .import keyNormal, KeyFrom, nationality

        .segment "OVL140"

        jmp German              ; entry 0
        jmp English             ; entry 3
        jmp OvKeys              ; entry 6

OvKeys: lda argR2
        beq English
        lda nationality         ; (1: German)
        bne German
English:
        ldy #0
        beq Copy
German: ldy #1

; Copy: Y = 0 the English tables, else the German ones, into the
; resident keyboard (with interrupts off: the keyboard scan reads them).
Copy:   php
        sei
        ldx #127
@keys:  lda KeysEn,x
        cpy #0
        beq :+
        lda KeysDe,x
:       sta keyNormal,x
        dex
        bpl @keys
        ldx #2 * KEYS_N - 1
@cbm:   lda CbmEn,x
        cpy #0
        beq :+
        lda CbmDe,x
:       sta KeyFrom,x
        dex
        bpl @cbm
        plp
        ldx #0
        rts

KeysEn: KEYS_ENGLISH
KeysDe: KEYS_GERMAN
CbmEn:  CBM_ENGLISH
CbmDe:  CBM_GERMAN
        .assert * - KeysEn = 2 * 128 + 4 * KEYS_N, error, "locale.s: a table's length"
