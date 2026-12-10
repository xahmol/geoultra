; Safe start (overlay module 139; issue #24, the user's decision of
; 2026-12-05): CTRL held at the cold start gives a session with the
; defaults, so that a setting or a leftover that keeps GeoUltra from
; starting can be repaired in Settings. guSafe (info.s, $C0FE) bit 7
; tells the others: the hibernated session is not resumed (hibresume.s),
; no auto-execs (autoexec.s), the desktop's own settings and theme not
; read and nothing written (inifile.s), and the desktop says so once
; (note.s). Here: the [system] settings that change how GeoUltra runs,
; read by MountAll just before, back to their defaults. The mounts and
; the serial numbers stay. Nothing on the stick is changed. Own code.

        .include "geos.inc"
        .include "hw.inc"

        .import guSafe, startGush, turboOff, turboStep, hibLimit
.ifdef BYPASS
        .import bypassOn        ; (the serial bypass module: BYPASS=1 only)
.endif

        .segment "OVL139"
        .scope Mod139

        jmp SafeStart           ; entry 0 (init.s, after MountAll)

; SafeStart (the cold start, $01 = $35): CTRL (column 7, row bit 2)
; held: guSafe set, the settings back. Destroys A, X.
SafeStart:
        lda #$7F
        sta $DC00
        lda $DC01
        ldx #$FF
        stx $DC00
        and #$04
        bne @end
        lda #$80
        sta guSafe
        lda #0
.ifdef BYPASS
        sta bypassOn            ; protection=bypass: off
.endif
        sta startGush           ; start=gush: the desktop
        sta turboOff            ; turbo=: full speed
        sta hibLimit            ; hibernate=: no automatic saves
        stx turboStep           ; ($FF: full speed)
@end:   rts

        .endscope
