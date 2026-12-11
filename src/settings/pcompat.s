; GeoUltra Settings: the Compatibility page (overlay 1, ovl.s; the user's
; decision of 2026-12-10: the Programs group's first tab; docs/design/
; SETTINGS.md). What helps old programs run, as [system] keys the kernal
; reads at the start (mount.s): the year-2000 correction (y2k=off turns
; it off), the backup copy at the first write-back (backup=off) and the
; protection bypass for licensed copies (protection=bypass, bypass.s;
; moved here from the Serials page, its disclaimer with it). All from
; the next fresh start. Also the Language page (the System group): the
; programs' character set (charset=de, #32; from the System page).
; Own design and code.

        .include "geos.inc"
        .include "settings.inc"

        .import ChoiceDraw, ChoicePress, IniFind, Plain
        .export Ov_CompatDraw, Ov_CompatPress, Ov_LangDraw, Ov_LangPress

        .segment "OV1"

ROW0            = PAGE_TOP + 20 ; the rows' baselines
DY              = 20
COL1            = 172
COL2            = 236
NOTE_Y          = ROW0 + 3 * DY ; the notes and the disclaimer
NOTE_X          = PAGE_LEFT + 2
        .assert NOTE_Y + 4 * 11 <= PAGE_BOTTOM, error, "pcompat.s: the notes below the page"

; Ov_CompatDraw: the rows, then the notes (the start they take effect
; at, the bypass's disclaimer).
Ov_CompatDraw:
        lda #<Rows
        ldx #>Rows
        jsr ChoiceDraw
        ldx #0
@note:  stx at
        lda NoteLo,x
        sta r0L
        lda NoteHi,x
        sta r0H
        lda #<NOTE_X
        sta r11L
        lda #>NOTE_X
        sta r11H
        lda NoteY,x
        sta r1H
        jsr PutString
        ldx at
        inx
        cpx #NOTES_N
        bcc @note
        rts

; Ov_CompatPress: a click on the rows; the bypass switched on: the
; disclaimer (as the Serials page had it).
Ov_CompatPress:
        jsr Bypass
        sta wasOn
        lda #<Rows
        ldx #>Rows
        jsr ChoicePress
        jsr Bypass
        bit wasOn
        bmi @end
        tax
        bpl @end
        lda #<DiscDlg
        ldx #>DiscDlg
        jmp Plain
@end:   rts

; Ov_LangDraw, Ov_LangPress: the Language page (the System group's
; fourth tab; the user, 2026-12-10: with the language packs and the
; screens' own language to come, #33, a page of its own): the programs'
; character set (charset=de, #32), from the next fresh start.
Ov_LangDraw:
        lda #<LangRows
        ldx #>LangRows
        jsr ChoiceDraw
        lda #<LNote1
        sta r0L
        lda #>LNote1
        sta r0H
        lda #<NOTE_X
        sta r11L
        lda #>NOTE_X
        sta r11H
        lda #ROW0 + 2 * DY
        sta r1H
        jsr PutString
        lda #<LNote2
        sta r0L
        lda #>LNote2
        sta r0H
        lda #<NOTE_X            ; (PutString moved r11 past 255: both bytes)
        sta r11L
        lda #>NOTE_X
        sta r11H
        lda #ROW0 + 2 * DY + 11
        sta r1H
        jmp PutString
Ov_LangPress:
        lda #<LangRows
        ldx #>LangRows
        jmp ChoicePress

LangRows:
        .byte 1
        .byte ROW0                      ; programs' characters (#32)
        .word LChar, SSystem, KChar
        .byte 2, 0
        .word COL1, TEnglish, 0
        .word COL2, TGerman, VGerman

; Bypass: A = $80 when [system] protection=bypass, else 0.
Bypass: lda #<SSystem
        sta r0L
        lda #>SSystem
        sta r0H
        lda #<KProt
        sta r1L
        lda #>KProt
        sta r1H
        jsr IniFind
        bcs @off
        ldy #5                  ; "bypass" (any case)
@c:     lda (r2),y
        ora #$20
        cmp VBypass,y
        bne @off
        dey
        bpl @c
        lda #$80
        rts
@off:   lda #0
        rts

Rows:   .byte 3
        .byte ROW0                      ; the year-2000 correction (y2k.s)
        .word LY2k, SSystem, KY2k
        .byte 2, 0
        .word COL1, TOn, 0
        .word COL2, TOff, VOff
        .byte ROW0 + DY                 ; the backup copy (writeback.s)
        .word LBackup, SSystem, KBackup
        .byte 2, 0
        .word COL1, TOn, 0
        .word COL2, TOff, VOff
        .byte ROW0 + 2 * DY             ; the protection bypass (bypass.s)
        .word LBypass, SSystem, KProt
        .byte 2, 0
        .word COL1, TOff, 0
        .word COL2, TOn, VBypass

NOTES_N         = 4
NoteLo: .byte <Note1, <Note2, <Disc1, <Disc2
NoteHi: .byte >Note1, >Note2, >Disc1, >Disc2
NoteY:  .byte NOTE_Y, NOTE_Y + 11, NOTE_Y + 28, NOTE_Y + 39
Note1:  .byte "These take effect at the next", 0
Note2:  .byte "fresh start.", 0
LNote1: .byte "German: German GEOS's keyboard and", 0
LNote2: .byte "umlauts, from the next fresh start.", 0
Disc1:  .byte "Bypass: for applications you own a", 0
Disc2:  .byte "licensed copy of; your responsibility.", 0
DiscDlg:                        ; (DESIGN.md's wording, the user's of
        .byte DEF_DB_POS | 1    ; 2026-10-29; as the Serials page had it)
        .byte DBTXTSTR, TXT_LN_X, 16
        .word DiscA
        .byte DBTXTSTR, TXT_LN_X, 28
        .word DiscB
        .byte DBTXTSTR, TXT_LN_X, 40
        .word DiscC
        .byte DBTXTSTR, TXT_LN_X, 52
        .word DiscD
        .byte OK, DBI_X_2, DBI_Y_2
        .byte 0
DiscA:  .byte "For applications you own a", 0
DiscB:  .byte "licensed copy of. GEOS software", 0
DiscC:  .byte "is still under copyright; use is", 0
DiscD:  .byte "your own responsibility.", 0

LY2k:           .byte "Year 2000", 0
LBackup:        .byte "Backup copy", 0
LChar:          .byte "Programs", 0
LBypass:        .byte "Bypass", 0
TOn:            .byte "on", 0
TOff:           .byte "off", 0
TEnglish:       .byte "English", 0
TGerman:        .byte "German", 0
VOff:           .byte "off", 0
VGerman:        .byte "de", 0
VBypass:        .byte "bypass", 0
SSystem:        .byte "system", 0
KY2k:           .byte "y2k", 0
KBackup:        .byte "backup", 0
KChar:          .byte "charset", 0
KProt:          .byte "protection", 0
at:             .byte 0
wasOn:          .byte 0
