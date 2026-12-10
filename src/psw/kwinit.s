; GU PostScript: the keywords' strings (#39; keyword.s fills them in),
; psw's VLIR record 2, linked to run at KWINIT_AT (in FONTBUF, psw.cfg
; KWI): read and run once by ProcLoad (emit.s) while record 1, the prolog
; with the languages' words and month names, is in FONTBUF; not kept
; after. The date and time as geoWrite 2.1 writes them (behaviour read
; in mist64's reassembled geoWrite, module 7; gwps keyword_strings). The
; year: 2000 + GEOS's two digits, as GeoUltra's year-2000 correction
; gives Berkeley's programs. Own code.

        .include "psw.inc"

        .export KwInit
        .import Num, NumW, Put, End, kwBuf, form, dateS, timeS, pageS
        .importzp kp, sp

year            = $8516         ; GEOS's clock
month           = $8517
day             = $8518
hour            = $8519
minutes         = $851A
nationality     = $C010

        .segment "KWINIT"

; KwInit (ProcLoad, the record in FONTBUF; X/A = its length, the prolog
; ended by its zero byte): the language's three words (kw*) and the
; date and time strings made. Destroys A, X, Y, r0-r3.
KwInit: lda #<FONTBUF
        sta kp
        lda #>FONTBUF
        sta kp + 1
        jsr Skip                ; past the prolog
        ldx nationality         ; (an unknown one: English)
        cpx #2
        bcc :+
        ldx #0
:       stx tmp
@lang:  lda tmp                 ; past the languages before it
        beq @here
        jsr KpInc                 ; (its form byte)
        ldx #KW_N + 12
:       jsr Skip
        dex
        bne :-
        dec tmp
        jmp @lang
@here:  ldy #0
        lda (kp),y
        sta form
        jsr KpInc
        ldx #0                  ; the words, each up to KW_LEN - 1
@word:  ldy #0
:       lda (kp),y
        sta kwBuf,x
        inx
        iny
        cmp #0
        bne :-
        jsr Skip
        txa                     ; (each KW_LEN apart)
        clc
        adc #KW_LEN - 1
        and #<~(KW_LEN - 1)
        tax
        cpx #KW_N * KW_LEN
        bcc @word
        ldx month               ; the month's name: kp to it
        dex
        beq @date
:       jsr Skip
        dex
        bne :-
@date:  lda #<dateS             ; the date
        sta sp
        lda #>dateS
        sta sp + 1
        lda form
        bne @eu
        jsr Month               ; "December 10, 2026"
        lda day
        jsr Num
        lda #','
        jsr Put
        lda #' '
        jsr Put
        jmp @year
@eu:    lda day                 ; "10. Dezember 2026"
        jsr Num
        lda #'.'
        jsr Put
        lda #' '
        jsr Put
        jsr Month
@year:  lda year
        clc
        adc #<2000
        pha
        lda #>2000
        adc #0
        tax
        pla
        ldy #1
        jsr NumW
        jsr End
        lda #<timeS             ; the time
        sta sp
        lda #>timeS
        sta sp + 1
        lda hour
        ldx form
        bne :+
        cmp #12                 ; 12-hour: 0 and 12 are 12
        bcc :+
        sbc #12
:       cmp #0
        bne :+
        ldx form
        bne :+
        lda #12
:       jsr Num
        lda #':'
        jsr Put
        lda minutes
        ldx #0
        ldy #2
        jsr NumW
        lda #' '
        jsr Put
        lda form
        bne @end
        lda #'A'
        ldx hour
        cpx #12
        bcc :+
        lda #'P'
:       jsr Put
        lda #'M'
        jsr Put
@end:   jsr End
        ldx #10                 ; pageS: every digit, for the first pass
:       lda Digits - 1,x        ; (gwps write: PAGE as "0123456789")
        sta pageS - 1,x
        dex
        bne :-
        stx pageS + 10
        rts
Digits: .byte "0123456789"

; Month: the name at kp (to its zero) to the string, then a space.
Month:  ldy #0
        lda (kp),y
        beq :+
        jsr Put
        jsr KpInc
        jmp Month
:       lda #' '
        jmp Put

; Skip: kp past the next zero byte. KpInc: kp one on. Keep X.
Skip:   ldy #0
        lda (kp),y
        php
        jsr KpInc
        plp
        bne Skip
        rts
KpInc:  inc kp
        bne :+
        inc kp + 1
:       rts

