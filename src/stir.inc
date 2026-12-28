; STIR: the dice and the cards turn. In each room's own slice, because the fixed one is full.
        MAC STIR
        ldy #11                 ; eleven steps of a 32-bit shift register, ARCANON's
.step   lsr rnd+3
        ror rnd+2
        ror rnd+1
        ror rnd
        bcc .no
        lda rnd+3
        eor #$80
        sta rnd+3
        lda rnd+2
        eor #$20
        sta rnd+2
        lda rnd
        eor #$03
        sta rnd
.no     dey
        bne .step
        ENDM
