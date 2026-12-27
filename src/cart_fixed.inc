; This cartridge's own routines in the fixed slice: what must run while another
; slice than the game's is in the window.
;
;   GaKernel  to the board, which comes back to GaGive
;   Later     nothing, for 12 cycles
;   FarStr    half a line of words from another slice. ARCANON's
;   Noise, Sound

        SUBROUTINE
GaKernel
        lda #SL_BOARD
        sta $3F
        jmp Board
GaGive  jsr Return              ; long after the HMOVE that put the sprites back
        sta HMCLR
        jmp HiTail
SayCol  .byte $2E

        SUBROUTINE
Noise   sta loud                ; A how loud, X what kind, Y how high
        stx AUDC0
        sty AUDF0
        rts
        SUBROUTINE
Sound   lda loud
        beq .off
        lda frame
        and #1
        bne .off
        dec loud
.off    lda loud
        sta AUDV0
        rts

; FarStr: 12 characters of the line at tptr, in slice wslice, to row trow.
; A = 0 the left half, 12 the right. A tick more than the kit's DrawStr.
        SUBROUTINE
FarStr  sta tcol
        clc
        adc tptr
        sta tptr
        bcc .n
        inc tptr+1
.n      lda #12
        sta tlen
        lda curslice
        pha
        lda wslice
        sta curslice
        sta $3F
        jsr DrawStr
        pla
        sta curslice
        sta $3F
        rts
