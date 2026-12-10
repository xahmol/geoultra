; File engine: FE_PDFCOL, the colour of GU PDF's pages (modules 136, a
; band, and 137, a page's end;
; docs/design/DESIGN.md "Colour in GU PDF", the user's decisions of
; 2026-12-02). GU PDF (src/printer/pdf.s) writes a page as a 640 x 752
; image mask; with colour it also needs the 80 x 94 cards' ink colours,
; one byte a card, as an image the mask stencils (PDF 1.3 explicit
; masking). They come a band at a time with PrintBuffer, but the image
; can only be written when the page is done, and the driver has no room
; for 7520 bytes: so each band's 80 bytes go to a file in the print
; folder, gupdf.tmp (the driver also sends a band without colour for
; each blank band it adds, so the file holds all 94), and at the page's
; end they are copied to the end of the PDF (which the driver has closed
; meanwhile; its length from the driver: the Ultimate's "open always"
; does not move to the end) and the file deleted. The Ultimate's DOS has
; one open file: the copy reads a piece of gupdf.tmp, closes it, writes
; the piece to the PDF, closes that, and so on. Own code.
;
; Calls (A = FE_PDFCOL):
;   r2H = 0, a band: r0 = PrintBuffer's 80 colour bytes (0: none, black
;     ink on white paper: $01; the blank bands at a page's end too),
;     r1 = the PDF's path, r4 = the rows written before the band (a
;     multiple of 8; 0: gupdf.tmp made anew). Each card's colour byte at
;     r4 x 10 (the band x 80) in gupdf.tmp (the Ultimate's "open always"
;     starts at 0).
;   r2H = 1 or 2, the page's end: r1 = the PDF's path, r0 and r2L its
;     length (bytes 0-1, 2). gupdf.tmp's bytes written at that place: 1
;     their low nibbles (the cards' paper), 2 their high nibbles (the ink;
;     gupdf.tmp deleted after it). r0, r2L = the PDF's new length.
; X = 0 or the error.

        .include "geos.inc"
        .include "hw.inc"
        .include "kcalls.inc"
        .include "engine.inc"

        .import OvlCall, SysRAMOp

PIECE           = 120           ; bytes per READ and WRITE (as module 63)

; In the work area (they survive UExec's overlay calls), over feInfo as
; FE_MOUNT's: FE_PDFCOL is no copy or mount.
pOff            = feInfo        ; gupdf.tmp's bytes copied (3)
pDone           = feInfo + 3    ; bytes written to the PDF (2)
pGot            = feInfo + 5    ; this piece's bytes
pIdx            = feInfo + 6    ; a loop's index (UPut destroys Y)
pCol            = feInfo + 7    ; $80: the page has colour (module 138)

        .segment "OVL136"
        .scope Mod136

        jmp OvPdfCol            ; entry 0

        .include "fereu.inc"
        .include "feult.inc"
        .include "fehome.inc"

OvPdfCol:
        jsr Home                ; into the home folder, then "print"
        txa
        bne @ret
        lda #U_CD
        jsr UBegin
        ldx #PrintDir - Names
        jsr PutName
        jsr Exec
        beq :+
@ret:   rts
:       lda argR2+1
        beq :+
        jmp PageEnd             ; (module 137)
:

; A band: its ink colours to gupdf.tmp at band x 80 (made anew at 0).
        lda argR4
        ora argR4+1
        tax
        lda #UO_WRITE
        cpx #0
        bne :+
        lda #UO_ALWAYS
:       jsr OpenTmp
        beq :+
        rts
:       lda argR4               ; r5 = rows x 10 (x 2 in r6, x 8)
        asl a
        sta r5L
        sta r6L
        lda argR4+1
        rol a
        sta r5H
        sta r6H
        asl r5L
        rol r5H
        asl r5L
        rol r5H
        clc
        lda r5L
        adc r6L
        sta r5L
        lda r5H
        adc r6H
        sta r5H
        lda #U_SEEK
        jsr UBegin
        lda r5L
        jsr UPut
        lda r5H
        jsr UPut
        lda #0
        jsr UPut
        jsr UPut
        jsr Exec
        bne @shut
        lda #U_WRITE
        jsr UBegin
        lda #80
        jsr UPut
        lda #0
        jsr UPut
        sta pIdx
@card:  lda argR0               ; (0: none: black ink on white, $01)
        ora argR0+1
        bne :+
        lda #$01
        bne @put                ; (always)
:
        lda argR0
        sta r5L
        lda argR0+1
        sta r5H
        ldy pIdx
        lda (r5),y              ; (the whole byte: ink and paper; a page
@put:   jsr UPut                ; without colour: module 138 decides)
        inc pIdx
        lda pIdx
        cmp #80
        bne @card
        jsr Exec
@shut:  jmp Close
Ret:    rts

PageEnd:                        ; (r2H 1: module 137, then gupdf.tmp away;
        jsr End137              ; an error of the delete is dropped)
        txa
        bne @end
        clc                     ; r0, r2L = the PDF's new length
        lda argR0
        adc pDone
        sta argR0
        lda argR0+1
        adc pDone+1
        sta argR0+1
        bcc :+
        inc argR2
:       lda argR2+1             ; (after the ink, the second pass)
        cmp #2
        bne @end
        lda #U_DELETE
        jsr UBegin
        ldx #TmpName - Names
        jsr PutName
        jsr Exec
        ldx #0
@end:   rts
End137: jsr OvlCall
        .byte 137, 0

; OpenTmp: gupdf.tmp opened with attribute A. X = 0 or the error, Z set
; when none.
OpenTmp:
        pha
        lda #U_OPEN
        jsr UBegin
        pla
        jsr UPut
        ldx #TmpName - Names
        jsr PutName
        ; (falls into Exec)

; Exec: uCmd sent, no data back. X = 0 or the error, Z set when none.
Exec:   jsr UNoData
        jsr UExec
        txa
        rts

; Close: the open file closed; X = the first error (X at the call, else
; the close's), Z set when there was none.
Close:  stx feMN
        lda #U_CLOSE
        jsr UBegin
        jsr Exec
        lda feMN
        beq :+
        tax
:       txa
        rts

; PutName: Names + X (zero-ended) to uCmd. Destroys A, X, Y.
PutName:
        lda Names,x
        beq :+
        jsr UPut
        inx
        bne PutName
:       rts

Names:
PrintDir:       .byte "print", 0
TmpName:        .byte "gupdf.tmp", 0

        .endscope

        .segment "OVL137"
        .scope Mod137

        jmp OvPageEnd           ; entry 0

        .include "feult.inc"

; OvPageEnd (module 136, in the print folder already): gupdf.tmp's bytes
; written to the PDF from its end on, a piece at a time.
OvPageEnd:
        jsr Scan                ; (module 138: pCol)
        txa
        beq :+
        rts
:       lda #0
        sta pOff
        sta pOff+1
        sta pOff+2
        sta pDone
        sta pDone+1
@piece: lda #UO_READ            ; a piece of gupdf.tmp
        jsr OpenTmp
        beq :+
        rts
:       lda #U_SEEK
        jsr UBegin
        lda pOff
        jsr UPut
        lda pOff+1
        jsr UPut
        lda pOff+2
        jsr UPut
        lda #0
        jsr UPut
        jsr Exec
        bne @shut
        lda #U_READ
        jsr UBegin
        lda #PIECE
        jsr UPut
        lda #0
        jsr UPut
        lda #<diskBlkBuf        ; (Home's; free now)
        sta r0L
        clc
        adc #PIECE
        sta uEnd
        lda #>diskBlkBuf
        sta r0H
        adc #0
        sta uEnd+1
        jsr UExec
        lda r0L                 ; the bytes that came (one page: r0H the
        sec                     ; same; a failed READ leaves r0, 0 bytes)
        sbc #<diskBlkBuf
        sta pGot
@shut:  jsr Close
        bne @ret
        lda pGot
        beq @ret                ; (X = 0: all copied)
        jsr OpenPdf             ; the piece at the PDF's end
        beq :+
        jmp Close               ; (a failed SEEK leaves it open: closed,
:                               ; the first error kept)
        lda #U_WRITE
        jsr UBegin
        lda pGot
        jsr UPut
        lda #0
        jsr UPut
        sta pIdx
@byte:  ldx pIdx
        lda diskBlkBuf,x
        bit pCol                ; a page without colour: every card black
        bmi :+                  ; on white
        lda #$01
:       ldy argR2+1             ; pass 1: the paper (low nibble), 2: the
        dey                     ; ink (high nibble)
        bne @ink
        and #$0F
        bpl @put                ; (always)
@ink:   lsr a
        lsr a
        lsr a
        lsr a
@put:   jsr UPut
        inc pIdx
        lda pIdx
        cmp pGot
        bne @byte
        jsr Exec
        jsr Close
        bne @ret
        clc                     ; on in both
        lda pOff
        adc pGot
        sta pOff
        bcc :+
        inc pOff+1
        bne :+
        inc pOff+2
:       clc
        lda pDone
        adc pGot
        sta pDone
        bcc :+
        inc pDone+1
:       lda pGot
        cmp #PIECE
        bne @ret                ; (fewer: the end; X = 0)
        jmp @piece
@ret:   rts

; OpenTmp: gupdf.tmp opened with attribute A. X = 0 or the error, Z set
; when none.
OpenTmp:
        pha
        lda #U_OPEN
        jsr UBegin
        pla
        jsr UPut
        ldx #TmpName - Names
        jsr PutName
        jmp Exec

; OpenPdf: the PDF (its path's last part, r1 at the call) opened for
; writing and set to its length + pDone (r0, r2L at the call). X = 0 or
; the error, Z set when none; with an error the caller closes (the open
; may have worked and the SEEK failed).
OpenPdf:
        lda #U_OPEN
        jsr UBegin
        lda #UO_WRITE
        jsr UPut
        lda argR1               ; after its last "/"
        sta r5L
        lda argR1+1
        sta r5H
        ldy #$FF
        ldx #0
@find:  iny
        lda (r5),y
        beq @name
        cmp #'/'
        bne @find
        iny
        tya
        tax                     ; (the part's start)
        dey
        jmp @find
@name:  stx pIdx
@ch:    ldy pIdx
        lda (r5),y
        beq @open
        jsr UPut
        inc pIdx
        bne @ch                 ; (always)
@open:  jsr Exec
        bne @end
        lda #U_SEEK             ; its length + pDone
        jsr UBegin
        clc
        lda argR0
        adc pDone
        jsr UPut
        lda argR0+1
        adc pDone+1
        jsr UPut
        lda argR2
        adc #0
        jsr UPut
        lda #0
        jsr UPut
        jmp Exec
@end:   rts

; Exec: uCmd sent, no data back. X = 0 or the error, Z set when none.
Exec:   jsr UNoData
        jsr UExec
        txa
        rts

; Close: the open file closed; X = the first error (X at the call, else
; the close's), Z set when there was none.
Close:  stx feMN
        lda #U_CLOSE
        jsr UBegin
        jsr Exec
        lda feMN
        beq :+
        tax
:       txa
        rts

; PutName: Names + X (zero-ended) to uCmd. Destroys A, X, Y.
PutName:
        lda Names,x
        beq :+
        jsr UPut
        inx
        bne PutName
:       rts

Scan:   jsr OvlCall
        .byte 138, 0

Names:
TmpName:        .byte "gupdf.tmp", 0

        .endscope

        .segment "OVL138"
        .scope Mod138

        jmp OvScan              ; entry 0

        .include "feult.inc"

; OvScan (module 137, in the print folder already): pCol = $80 when a
; card of the page in gupdf.tmp has colour, else 0. No colour means every
; card has the system's paper colour (screencolors' low nibble) with
; black or the system's ink, or is $01 (black on white: the bands without
; colour): geoPaint outside its colour mode passes screencolors for empty
; cards and black on the system's paper for cards with drawing (the
; user's print, 2026-12-04: 7200 $BF, 430 $0F, 320 $01). A page with colour
; prints every card as it came, also those in the system's colours (the
; user's choice, 2026-12-04: a colour picture may use them on purpose;
; the theme in use must not change a colour print). Reads gupdf.tmp a
; piece at a time (as module 137 copies it). X = 0 or the error.
OvScan: lda screencolors        ; r4L: the system's paper, r4H: its ink
        and #$0F
        sta r4L
        lda screencolors
        and #$F0
        sta r4H
        lda #0
        sta pCol
        sta pOff
        sta pOff+1
        sta pOff+2
@piece: lda #UO_READ
        jsr OpenTmp
        beq :+
        rts
:       lda #U_SEEK
        jsr UBegin
        lda pOff
        jsr UPut
        lda pOff+1
        jsr UPut
        lda pOff+2
        jsr UPut
        lda #0
        jsr UPut
        jsr Exec
        bne @shut
        lda #U_READ
        jsr UBegin
        lda #PIECE
        jsr UPut
        lda #0
        jsr UPut
        lda #<diskBlkBuf
        sta r0L
        clc
        adc #PIECE
        sta uEnd
        lda #>diskBlkBuf
        sta r0H
        adc #0
        sta uEnd+1
        jsr UExec
        lda r0L                 ; the bytes that came
        sec
        sbc #<diskBlkBuf
        sta pGot
@shut:  jsr Close
        bne @ret
        ldx #0
@byte:  cpx pGot
        beq @next
        lda diskBlkBuf,x
        inx
        cmp #$01
        beq @byte
        tay
        and #$0F                ; the system's paper?
        cmp r4L
        bne @col
        tya
        and #$F0                ; and black or the system's ink?
        beq @byte
        cmp r4H
        beq @byte
@col:   lda #$80                ; colour: done
        sta pCol
        ldx #0
@ret:   rts
@next:  clc                     ; the next piece
        lda pOff
        adc pGot
        sta pOff
        bcc :+
        inc pOff+1
        bne :+
        inc pOff+2              ; (as module 137's copy; the nineteenth sweep)
:       lda pGot
        cmp #PIECE
        bne @end                ; (fewer: the end, no colour; X = 0)
        jmp @piece
@end:   ldx #0
        rts

; OpenTmp: gupdf.tmp opened with attribute A. X = 0 or the error, Z set
; when none.
OpenTmp:
        pha
        lda #U_OPEN
        jsr UBegin
        pla
        jsr UPut
        ldx #0
@ch:    lda TmpName,x
        beq Exec
        jsr UPut
        inx
        bne @ch

; Exec: uCmd sent, no data back. X = 0 or the error, Z set when none.
Exec:   jsr UNoData
        jsr UExec
        txa
        rts

; Close: the open file closed; X = the first error (X at the call, else
; the close's), Z set when there was none.
Close:  stx feMN
        lda #U_CLOSE
        jsr UBegin
        jsr Exec
        lda feMN
        beq :+
        tax
:       txa
        rts

TmpName:        .byte "gupdf.tmp", 0

        .endscope

