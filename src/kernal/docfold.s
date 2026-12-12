; A document in another folder than its program, on the same drive
; (overlay module 150; issue #47, the user's decision 2026-12-11).
; GEOS keeps one current folder per drive. To start a program for a
; document, the desktop makes the program's folder current (appfind.s
; AppGo); when that folder is not above the document's, the document's
; folder on that drive was lost and the program did not find its
; document (geoWrite: error 1:05). Now:
;
; 1. The desktop calls FE_DOCFOLD just before it leaves the document's
;    folder: that folder waits (appDrv bit 7, appT/appS).
; 2. LdApplic's AppGate (sysdrive.s, module 15) arms what waits (bit 6)
;    and drops anything older: a start that fails after arming leaves
;    nothing for the next one.
; 3. After the program is loaded from its folder, before it runs
;    (LdApplic: Y2kApp, module 134 calls entry 3), the armed folder is
;    made current on the current drive (the document's, under whatever
;    letter drvswap.s gave it), the program's folder is kept in appT/appS
;    with appDrv = that drive, the drive opened again (curDirHead and the
;    disk name: a native folder's own name) and the name given to the
;    program as its document's disk (dataDiskName), so that both agree.
; 4. While it runs, a search that the folders above the document's
;    did not answer tries the program's folder once (rootmerge.s, Up):
;    the program finds its own file (geoWrite's records, geoPaint's
;    FindFTypes for its class).
;
; The three bytes are resident (CODE), so each task's snapshot and a
; hibernated session keep their own. Own code.

        .include "geos.inc"
        .include "kcalls.inc"
        .include "engine.inc"
        .include "docfold.inc"

        .export appDrv, appT, appS
        .import folderT, folderS

GetPtrCurDkNm   = $C298         ; GEOS jump table
CopyFString     = $C268
NAME_LEN        = 16            ; a disk name (dataDiskName holds 16 and 0)


        .segment "CODE"         ; (resident; the last free bytes)

appDrv:         .byte 0         ; APP_WAIT or APP_ARMED (appT/S the
                                ; document's folder), or the drive whose
                                ; current program came from appT/S, or 0
appT:           .byte 0
appS:           .byte 0

        .segment "OVL150"
        .scope Mod150

        jmp OvDocFold           ; entry 0: FE_DOCFOLD (engine.s)
        jmp OvAtStart           ; entry 3: a program loaded (y2k.s)

; OvDocFold (FE_DOCFOLD): r0L = 1: the current drive's current folder
; waits for the next program start; 0: nothing waits. X = 0.
OvDocFold:
        lda argR0
        beq @set                ; (A = 0: nothing waits)
        ldx curDrive
        lda folderT-8,x
        sta appT
        lda folderS-8,x
        sta appS
        lda #APP_WAIT
@set:   sta appDrv
        ldx #0
        rts

; OvAtStart (LdApplic, after the program's load, before its start): the
; armed document folder current on the current drive, the program's
; folder kept (above). Nothing armed: appDrv = 0 (a program from
; anywhere else has no folder of its own to fall back on). Destroys A,
; X, Y, r0-r5 (LdApplic sets r0L, r2, r3, r7 again).
OvAtStart:
        bit appDrv
        bvs @armed
        lda #0
        sta appDrv
        rts
@armed: ldx curDrive
        stx appDrv
        lda folderT-8,x         ; the two folders change places
        ldy appT
        sta appT
        tya
        sta folderT-8,x
        lda folderS-8,x
        ldy appS
        sta appS
        tya
        sta folderS-8,x
        jsr OpenDisk            ; curDirHead and the disk name of the
        txa                     ; document's folder
        bne @end                ; (an error: the program will say so)
        ldx #r4
        jsr GetPtrCurDkNm
        lda #<dataDiskName
        sta r5L
        lda #>dataDiskName
        sta r5H
        ldx #r4
        ldy #r5
        lda #NAME_LEN
        jmp CopyFString
@end:   rts

        .endscope
