; GU PostScript: the header's and footer's keywords (#39), as geoWrite
; 2.1 prints them (behaviour read in mist64's reassembled geoWrite,
; module 7; tools/gwps.py fill_keywords, KEYWORDS): DATE, TIME and PAGE
; (German: DATUM, ZEIT, SEITE) anywhere in the text become the date
; ("December 10, 2026" / "10. Dezember 2026"), the time ("3:07 PM" /
; "15:07 ") and the page number (the file header's start page + the
; page's index). The words, month names and the date's form per language
; are in psw's record 1 after the prolog (tools/dev/mkpswprolog.py), the
; language by GEOS's nationality ($C010); kwinit.s (record 2, run once
; at the start) makes the strings, this part fills each page's header
; and footer. Own code.

        .include "psw.inc"

        .export KwFill, KwPage, startPg
        .export Num, NumW, Put, End, kwBuf, form, dateS, timeS, pageS
        .exportzp kp, sp
        .import recEnd, which

MoveData        = $C17E

        .segment "ZEROPAGE"

kp:     .res 2                  ; the record data / the text looked at
sp:     .res 2                  ; the string being made

        .segment "CODE"

; KwPage: pageS = startPg + A - 1 (the page A, counted from 1; before
; the first, KwInit left every digit there for the first pass).
KwPage: clc
        adc startPg
        pha
        lda startPg + 1
        adc #0
        tax
        pla
        sec
        sbc #1
        bcs :+
        dex
:       ldy #<pageS
        sty sp
        ldy #>pageS
        sty sp + 1
        ldy #1
        jsr NumW
        ; fall through
End:    lda #0                  ; the string's zero
Put:    ldy #0
        sta (sp),y
        inc sp
        bne :+
        inc sp + 1
:       rts

; Num: A in decimal (at least one digit) to the string. NumW: A/X, at
; least Y digits (by tens: the digits on the stack, then out). Destroys
; A, X, Y.
Num:    ldx #0
        ldy #1
NumW:   sta tmp
        stx tmp + 1
        sty minD
        ldy #0                  ; digits made
@div:   lda #0                  ; tmp / 10, the rest in A
        ldx #16
@bit:   asl tmp
        rol tmp + 1
        rol a
        cmp #10
        bcc :+
        sbc #10
        inc tmp
:       dex
        bne @bit
        pha
        iny
        lda tmp
        ora tmp + 1
        bne @div
@pad:   cpy minD
        bcs @out
        lda #0
        pha
        iny
        bne @pad
@out:   tya
        tax
:       pla
        ora #'0'
        jsr Put
        dex
        bne :-
        rts

; KwFill: the keywords in the record at tp..recEnd (buffer `which`:
; HEADBUF or FOOTBUF, HF_MAX bytes) replaced: rulers, font cards and
; graphics escapes passed over whole; a replacement that would not fit
; leaves the word. Destroys A, X, Y, r0-r2, kp.
KwFill: lda kwBuf              ; (no words: KwInit had no record)
        beq @rts
        lda tp
        sta kp
        lda tp + 1
        sta kp + 1
@loop:  lda kp                  ; kp < recEnd
        cmp recEnd
        lda kp + 1
        sbc recEnd + 1
        bcs @rts
        ldy #0
        lda (kp),y
        ldx #26                 ; (a ruler: 27 bytes)
        cmp #ESC_RULER
        beq @over
        ldx #3
        cmp #ESC_NEWCARDSET
        beq @over
        ldx #4
        cmp #ESC_GRAPHICS
        beq @over
        ldx #0                  ; each word
@word:  stx kwAt
        ldy #0
:       lda kwBuf,x
        beq @match
        cmp (kp),y
        bne @not
        inx
        iny
        bne :-
@not:   lda kwAt
        clc
        adc #KW_LEN
        tax
        cpx #KW_N * KW_LEN
        bcc @word
        ldx #0
@over:  inx                     ; X + 1 bytes on
        txa
        clc
        adc kp
        sta kp
        bcc @loop
        inc kp + 1
        bne @loop
@rts:   rts
@match: sty kwLen               ; the word's length
        lda kwAt
        lsr a                   ; (KW_LEN = 8: / 8 = the word's number)
        lsr a
        lsr a
        .assert KW_LEN = 8, error, "keyword.s: the shifts assume KW_LEN = 8"
        tax
        lda RepLo,x
        sta sp
        lda RepHi,x
        sta sp + 1
        ldy #$FF                ; its replacement's length
:       iny
        lda (sp),y
        bne :-
        sty repLen
        jsr Room                ; C clear: no room, the word left
        bcc @skip
        lda kp                  ; the rest moved: from kp + kwLen to kp +
        clc                     ; repLen, recEnd - (kp + kwLen) bytes
        adc kwLen
        sta r0L
        lda kp + 1
        adc #0
        sta r0H
        lda kp
        clc
        adc repLen
        sta r1L
        lda kp + 1
        adc #0
        sta r1H
        lda recEnd
        sec
        sbc r0L
        sta r2L
        lda recEnd + 1
        sbc r0H
        sta r2H
        ora r2L
        beq :+
        jsr MoveData
:       lda recEnd              ; recEnd += repLen - kwLen
        clc
        adc repLen
        sta recEnd
        bcc :+
        inc recEnd + 1
:       lda recEnd
        sec
        sbc kwLen
        sta recEnd
        bcs :+
        dec recEnd + 1
:       ldy repLen              ; the replacement in
        beq @skip
:       dey
        lda (sp),y
        sta (kp),y
        tya
        bne :-
        ldx repLen
        dex
        jmp @over
@skip:  ldx kwLen
        dex
        jmp @over

; Room: C clear when recEnd + repLen - kwLen fits in the buffer `which`
; (its start + HF_MAX).
Room:   ldx which
        lda recEnd
        clc
        adc repLen
        sta r0L
        lda recEnd + 1
        adc #0
        sta r0H
        lda r0L
        sec
        sbc kwLen
        sta r0L
        bcs :+
        dec r0H
:       lda BufEndLo - 1,x      ; (which: 1 header, 2 footer)
        cmp r0L
        lda BufEndHi - 1,x
        sbc r0H
        rts                     ; (C set: it fits)
BufEndLo: .byte <(HEADBUF + HF_MAX), <(FOOTBUF + HF_MAX)
BufEndHi: .byte >(HEADBUF + HF_MAX), >(FOOTBUF + HF_MAX)

RepLo:  .byte <dateS, <timeS, <pageS
RepHi:  .byte >dateS, >timeS, >pageS

        .segment "BSS"

kwBuf:  .res KW_N * KW_LEN
form:   .res 1                  ; 0: US, 1: German
dateS:  .res 24
timeS:  .res 10
pageS:  .res 11
startPg: .res 2                 ; the file header's start page ($89)
minD:   .res 1
kwAt:   .res 1
kwLen:  .res 1
repLen: .res 1
