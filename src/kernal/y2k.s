; The year 2000 for Berkeley's programs, in memory (issue #10). GEOS keeps
; the year in two digits (year, $8516: 26 for 2026); Berkeley's programs
; turn it into four with a fixed century:
;
;       lda year / clc / adc #$6C / sta zp / lda #$07 / adc #0
;
; ($076C, 1900), so geoPublish's "Created ... on" date said 1926. Werner
; Weicht's Y2K patches (1999) change that constant on disk to $07D0
; (2000); GeoUltra changes it in memory when such a program loads, so an
; unpatched copy prints the right year and the disk stays as it is.
; Credit: the pattern and the programs that use it are from Werner
; Weicht's Y2K patch notes (Y2K_Patch.doc, "Technicalyties", in his
; Y2KPATUS.ZIP, https://wweicht.hier-im-netz.de/); Bruce Thomas pointed us
; to them. No code of the patches is used: GeoUltra searches for the
; sequence itself. SETTINGS.INI [system] y2k=off switches it all off
; (mount.s reads it at the start).
;
; While a listed program runs (its class name, LdApplic: Y2kApp, module
; 134), every ReadFile (its own load, the overlays it reads with
; PointRecord and ReadFile, as geoPublish and geoWrite do) scans what it
; loaded (Y2kScan). Other programs pay nothing.
;
; DeskPack's Calendar (a desk accessory) keeps the century as two digit
; bytes, 1 and 9, at a different place in each version: Y2kDa (LdDeskAcc)
; changes them to 2 and 0 for the versions it knows, and only when every
; original byte is where it should be. Version 1.2: the two bytes after
; its jump table at $0406 (Werner Weicht's Calendar-Patch changes the
; same two bytes on disk); version 1.0: the immediate operands of its
; lda #1 / lda #9 at $067A and $067F (found here).

        .include "geos.inc"

        .export Y2kScan, Y2kApp, Y2kDa, y2kOn, y2kFrom, y2kOff
        .import OvlCall

O_GHCLASS       = $4D           ; the header's class name (permanent name)
CLASS_LEN       = 8             ; the characters compared

        .segment "DATA"

y2kOn:          .byte 0         ; $80: the running program is listed
y2kFrom:        .word 0         ; ReadFile's buffer at its start
y2kOff:         .byte 0         ; $80: SETTINGS.INI [system] y2k=off (mount.s)

        .segment "CODE"

; Y2kScan (ReadFile, Y2kApp): in y2kFrom..r7 every lda year / clc /
; adc #$6C followed by lda #$07 (its high byte, 9 bytes on) gets adc #$D0:
; the year 2000 + year. Destroys A, Y, r4.
Y2kScan:
        lda y2kFrom
        sta r4L
        lda y2kFrom+1
        sta r4H
@loop:  lda r4L                 ; r4 < r7?
        cmp r7L
        lda r4H
        sbc r7H
        bcs @end
        ldy #5                  ; the six bytes, from the last ($6C: most
@cmp:   lda (r4),y              ; places differ there at once)
        cmp Y2kPat,y
        bne @next
        dey
        bpl @cmp
        ldy #9                  ; (sta zp, then lda #$07)
        lda (r4),y
        cmp #$07
        bne @next
        ldy #5
        lda #$D0
        sta (r4),y
@next:  inc r4L
        bne @loop
        inc r4H
        bne @loop
@end:   rts

Y2kPat: .byte $AD, <year, >year, $18, $69, $6C

; Y2kApp (LdApplic, after LdFile; fileHeader = the program's header):
; y2kOn when its class name is listed, and its first part (y2kFrom..r7,
; just loaded) scanned. In module 134 (once per program start); then a
; document's folder (AppLoaded).
Y2kApp:
        jsr OvlCall
        .byte 134, 0

; Y2kDa (LdDeskAcc, after its ReadFile; fileHeader = its header): the
; century of the known desk accessory versions (module 134).
Y2kDa:
        jsr OvlCall
        .byte 134, 3

        .segment "OVL134"

        jmp AppLoaded
        jmp OvY2kDa

; AppLoaded (Y2kApp's entry: once per program start, after its load):
; the century, then a document's folder made current (docfold.s, module
; 150, issue #47). Destroys A, X, Y, r0-r5.
AppLoaded:
        jsr OvY2kApp
        jsr AtStart
        rts
AtStart:                        ; (a stub here: the return goes to the
        jsr OvlCall             ; caller, back in this module)
        .byte 150, 3

OvY2kApp:
        lda #0
        sta y2kOn
        bit y2kOff              ; (switched off: nothing)
        bmi @none
        ldx #0                  ; the list's entry
@class: stx entry
        lda Classes,x
        beq @none               ; (the list's end)
        ldy #0
@char:  lda Classes,x
        cmp fileHeader + O_GHCLASS,y
        bne @skip
        inx
        iny
        cpy #CLASS_LEN
        bne @char
        lda #$80                ; listed
        sta y2kOn
        jmp Y2kScan
@skip:  lda entry               ; the next entry
        clc
        adc #CLASS_LEN
        tax
        bne @class
@none:  rts

entry:  .byte 0

; OvY2kDa: the desk accessory's class name against each DaTable entry (all
; 16 characters); for the one that matches, first every row checked (its
; original byte), then all written. Destroys A, X, Y, r4.
OvY2kDa:
        bit y2kOff              ; (switched off: nothing)
        bmi @none
        lda #<DaTable
        sta r4L
        lda #>DaTable
        sta r4H
@entry: ldy #0
        lda (r4),y
        beq @none               ; (the table's end)
@class: lda (r4),y
        cmp fileHeader + O_GHCLASS,y
        bne @next
        iny
        cpy #16
        bne @class
        lda (r4),y              ; its rows
        sta rows
        lda #0                  ; check, then write
        sta pass
@pass:  ldx #0                  ; (the rows follow the count: 17 on)
        ldy #17
@row:   lda (r4),y              ; r5 = the row's address
        sta r5L
        iny
        lda (r4),y
        sta r5H
        iny
        sty at
        lda (r4),y              ; the original byte
        ldy #0
        bit pass
        bmi @put
        cmp (r5),y
        bne @none               ; another version: nothing changed
        beq @on
@put:   ldy at
        iny
        lda (r4),y              ; the new byte
        ldy #0
        sta (r5),y
@on:    ldy at
        iny
        iny
        inx
        cpx rows
        bne @row
        bit pass
        bmi @none
        lda #$80
        sta pass
        bne @pass
@next:  clc                     ; the next entry: 16 + 1 + 4 * rows
        ldy #16
        lda (r4),y
        asl a
        asl a
        adc #17
        adc r4L
        sta r4L
        bcc @entry
        inc r4H
        bne @entry
@none:  rts

rows:   .byte 0
pass:   .byte 0
at:     .byte 0

; The known desk accessory versions: class name (16 characters), row
; count, rows of (address, original byte, new byte).
DaTable:
        .byte "Calendar I  V1.2", 2
        .word $0406
        .byte $01, $02
        .word $0407
        .byte $09, $00
        .byte "Calendar I  V1.0", 2
        .word $067A
        .byte $01, $02
        .word $067F
        .byte $09, $00
        .byte 0

; The programs whose century Werner Weicht's patches change (geoWrite 2.1,
; geoMerge 2.1, geoPublish; GeosLQ's class name is not known here) and the
; geoLaser programs with the same code (geoLaser 2.1, geoPubLaser 1.0;
; Bruce Thomas's question, 2026-12-02), by the first CLASS_LEN characters
; of their class name.
Classes:
        .byte "geoWrite"
        .byte "GEOMERGE"
        .byte "geoPubli"
        .byte "GEOLASER"
        .byte "GEOPUBLA"
        .byte 0
