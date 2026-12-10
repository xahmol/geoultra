; File engine: FE_VALIDATE's map addressing (enginevalid.s: modules 146 and
; 148, each its own copy: an overlay module cannot call another's code). The used-block map lies in the call's scratch bank
; (vBank): one bit per block at 32 * track + sector / 8, sector 0 in bit 7
; (the order of a native drive's BAM, so module 147 compares a native
; track's 32 bytes at once). Own code; the checks follow Super Validate
; 64/128 by Paul B. Murdaugh (ReRUN, 1992; his documentation, behaviour
; only, with his permission of 2026-12-10).

; VAddr: SysRAMOp's arguments for vT/vS's byte of the map (into vByte,
; one byte), vMask its bit. Destroys A, X.
VAddr:  lda vT                  ; 32 * track + sector / 8
        lsr a
        lsr a
        lsr a
        sta r1H
        lda vT
        asl a
        asl a
        asl a
        asl a
        asl a
        sta r1L
        lda vS
        lsr a
        lsr a
        lsr a
        ora r1L
        sta r1L
        lda vS
        and #7
        tax
        lda BitTab,x
        sta vMask
        lda #<vByte
        sta r0L
        lda #>vByte
        sta r0H
        lda #1
        sta r2L
        lda #0
        sta r2H
        lda vBank
        sta r3L
        rts

BitTab: .byte $80, $40, $20, $10, $08, $04, $02, $01

; VSect: A = the sectors on track vT (0: 256, a native track); Z as A.
; Destroys X.
VSect:  lda vType
        cmp #DRV_1581
        bne :+
        lda #40
        rts
:       bcs @nat
        ldx vT                  ; 1541, 1571 (its second side as the first)
        cpx #36
        bcc :+
        txa
        sbc #35
        tax
:       lda #21
        cpx #18
        bcc @end
        lda #19
        cpx #25
        bcc @end
        lda #18
        cpx #31
        bcc @end
        lda #17
@end:   rts
@nat:   lda #0
        rts

