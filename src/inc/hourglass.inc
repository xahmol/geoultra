; The busy pointer: an hourglass, 11 x 14 pixels (own drawing), rows of
; three bytes (HOURGLASS_LEN), the rest of a sprite picture empty. Shared
; by the desktop (icons.s Busy) and the kernal (busy.s KGlass, #17).
HOURGLASS_LEN   = 42
        .byte $FF, $E0, $00, $80, $20, $00, $40, $40, $00, $3F, $80, $00
        .byte $1F, $00, $00, $0E, $00, $00, $04, $00, $00, $04, $00, $00
        .byte $0A, $00, $00, $11, $00, $00, $24, $80, $00, $4E, $40, $00
        .byte $BF, $A0, $00, $FF, $E0, $00
