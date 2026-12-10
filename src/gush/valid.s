; gush: validate [drive] (#11; docs/reference/GUSH_COMMANDS.md): the
; disk checked through FE_VALIDATE and its report shown. All well: the
; files and blocks, and the BAM written anew (the blocks freed and taken).
; An error: the part and the file, what is wrong with which block, and
; the block before it, where the chain can be cut (Super Validate 64/128's
; reports, by Paul B. Murdaugh; behaviour only, with his permission); the
; disk is left as it was and the line fails. Own code.

        .include "geos.inc"
        .include "gush.inc"

        .import ConPut, ConNewLine, FileEngine, argc, ArgR0, Print, Say, Fail
        .import Decimal, num, failed
        .export Ov_CmdValidate := CmdValidate

VR_WHAT         = 0             ; FE_VALIDATE's report (engine.inc)
VR_WHY          = 1
VR_T            = 2
VR_S            = 3
VR_PT           = 4
VR_PS           = 5
VR_REC          = 6
VR_PAGE         = 7
VR_NAME         = 8
VR_FILES        = 25
VR_BLOCKS       = 27
VR_FREED        = 29
VR_ALLOC        = 31
VR_LEN          = 33
VE_OPEN         = 1
VE_DIRPAGE      = 3
VE_HEADER       = 4
VE_RECORD       = 6

        .segment "OV3"                 ; (overlay 3, ovl.s)

; validate [path]: the drive of the path (else the current one).
CmdValidate:
        lda argc
        cmp #2
        bcs @path
        lda #<Dot
        sta r0L
        lda #>Dot
        sta r0H
        jmp @go
@path:  ldx #1
        jsr ArgR0
@go:    lda #<report
        sta r1L
        lda #>report
        sta r1H
        lda #FE_VALIDATE
        jsr FileEngine
        txa
        beq @show
        ldy #1
        lda argc
        cmp #2
        bcs :+
        ldy #$FF
:       jmp Fail
@show:  lda report+VR_WHAT
        bne Error
        ldx #VR_FILES           ; "12 files, 345 blocks in use"
        lda #<File
        ldy #>File
        jsr Count
        lda #<Comma
        ldy #>Comma
        jsr Print
        ldx #VR_BLOCKS
        jsr Blocks
        lda #<InUse
        ldy #>InUse
        jsr Say
        lda #<Written           ; "the BAM written anew: 3 blocks freed, 0 taken"
        ldy #>Written
        jsr Print
        ldx #VR_FREED
        jsr Blocks
        lda #<Freed
        ldy #>Freed
        jsr Print
        ldx #VR_ALLOC
        jsr Word
        lda #<Taken
        ldy #>Taken
        jmp Say

; Count: the report's word at X and the noun at A/Y, plural unless it is
; 1 ("1 file", "3 blocks"). Blocks: the noun "block".
Blocks: lda #<Block1
        ldy #>Block1
Count:  sta noun
        sty noun+1
        stx at
        jsr Word
        lda noun
        ldy noun+1
        jsr Print
        ldx at
        lda report+1,x
        bne :+
        lda report,x
        cmp #1
        beq @one
:       lda #'s'
        jmp ConPut
@one:   rts

; Error: the report's three lines; the line fails.
Error:  inc failed
        lda report+VR_WHAT      ; the part: a file's name first
        cmp #VE_OPEN
        bne :+
        lda #<W1
        ldy #>W1
        jmp Say
:       cmp #VE_HEADER
        bcc @part
        lda #<(report + VR_NAME)
        ldy #>(report + VR_NAME)
        jsr Print
        lda #<Colon
        ldy #>Colon
        jsr Print
@part:  ldx report+VR_WHAT
        lda WhatLo-1,x
        ldy WhatHi-1,x
        jsr Print
        lda report+VR_WHAT
        cmp #VE_DIRPAGE
        bne :+
        lda report+VR_PAGE
        jsr Byte
:       lda report+VR_WHAT
        cmp #VE_RECORD
        bne :+
        lda report+VR_REC
        jsr Byte
:       lda #<IsBad
        ldy #>IsBad
        jsr Say
        ldx report+VR_WHY       ; what is wrong with which block
        lda WhyLo-1,x
        ldy WhyHi-1,x
        jsr Print
        ldx #VR_T
        jsr Block
        ldx report+VR_WHY
        lda Why2Lo-1,x
        ldy Why2Hi-1,x
        jsr Say
        lda report+VR_PT        ; where the chain can be cut
        bne :+
        lda #<NoBefore
        ldy #>NoBefore
        jmp Say
:       lda #<Before
        ldy #>Before
        jsr Print
        ldx #VR_PT
        jsr Block
        jmp ConNewLine

; Block: "T/S" from the report at X.
Block:  stx at
        lda report,x
        jsr Byte
        lda #'/'
        jsr ConPut
        ldx at
        lda report+1,x
        ; fall through
; Byte: A in decimal.
Byte:   sta num
        lda #0
        sta num+1
        beq Num
; Word: the report's word at X in decimal.
Word:   lda report,x
        sta num
        lda report+1,x
        sta num+1
Num:    lda #0
        sta num+2
        sta num+3
        lda #1
        jmp Decimal

WhatLo: .byte <W1, <W2, <W3, <W4, <W5, <W6, <W7, <W8
WhatHi: .byte >W1, >W2, >W3, >W4, >W5, >W6, >W7, >W8
WhyLo:  .byte <Y1, <Y2, <Y3, <Y4
WhyHi:  .byte >Y1, >Y2, >Y3, >Y4
Why2Lo: .byte <Z1, <Z2, <Z3, <Z4
Why2Hi: .byte >Z1, >Z2, >Z3, >Z4

W1:     .byte "the disk cannot be opened", 0
W2:     .byte "the border block", 0
W3:     .byte "directory page ", 0
W4:     .byte "its header block", 0
W5:     .byte "its VLIR index", 0
W6:     .byte "VLIR record ", 0
W7:     .byte "the file", 0
W8:     .byte "the folder's header", 0
IsBad:  .byte " is bad", 0
Y1:     .byte "a link to ", 0
Y2:     .byte "block ", 0
Y3:     .byte "block ", 0
Y4:     .byte "folders too deep at ", 0
Z1:     .byte ", outside the disk", 0
Z2:     .byte " cannot be read", 0
Z3:     .byte " is used twice", 0
Z4:     .byte "", 0
Before: .byte "the block before it: ", 0
NoBefore: .byte "no block before it", 0
File:   .byte " file", 0
Block1: .byte " block", 0
Comma:  .byte ", ", 0
InUse:  .byte " in use", 0
Written: .byte "the BAM written anew: ", 0
Freed:  .byte " freed, ", 0
Taken:  .byte " taken", 0
Colon:  .byte ": ", 0
Dot:    .byte ".", 0

        .segment "BSS"

report: .res VR_LEN
at:     .res 1
noun:   .res 2
