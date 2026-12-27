; This cartridge's own routines in the fixed slice: what must run while another
; slice than the game's is in the window.
;
;   GaKernel  to the board, which comes back to GaGive
;   Later     nothing, for 12 cycles
;   FarStr    half a line of words from another slice. ARCANON's
;   Noise, Sound
; and what the game and the fortune share: Go, Tell, Put, Words, Held, Read, Counters, Stir, Tick

        SUBROUTINE
GaKernel
        bit view
        bvs Zoom
        lda view
        cmp #$20
        beq AllWords
        lda #SL_BOARD
        sta $3F
        jmp Board
AllWords ldy #78                ; no board: the kit's whole picture, which is words, in the colour the board left.
        sta WSYNC               ; It is late, so two lines go by in place of the top row, which is blank
        sta WSYNC
        jmp HiGo
GaGive  jsr Return              ; long after the HMOVE that put the sprites back
        sta HMCLR
        jmp HiTail
SayCol  .byte $2E
        include "zoom.inc"

; The QR code's: what must run while its bank of RAM is in the window, or another slice. HEXON's.
;   QrPut   A to the RAM at wp, and Y        QrTurn  the dots qmask of byte X, turned over
;   QrShow  the kernel, in the RAM           Peek    A = the byte at sptr, and Y, of slice dslice
;   QrGet   A = card Y of those kept there
        SUBROUTINE
QrPut   ldx #RAM_QR
        stx $3E
        sta (wp),y
AsBack  lda curslice
        sta $3F
        rts
QrTurn  lda #RAM_QR
        sta $3E
        lda $F000,x
        eor qmask
        sta $F000+WOFF,x
        jmp AsBack
QrGet   lda #RAM_QR
        sta $3E
        lda KEPT,y
        pha
        jsr AsBack
        pla
        rts
QrShow  lda #RAM_QR
        sta $3E
        jmp $F100               ; QrKern's copy
Peek    ldx dslice
        stx $3F
        lda (sptr),y
        ldx curslice
        stx $3F
        rts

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
FarGo   lda curslice            ; the same with tcol, tptr and tlen ready
        pha
        lda wslice
        sta curslice
        sta $3F
        jsr DrawStr
        pla
        sta curslice
        sta $3F
        rts

; Sign: the small picture A of Signs, in this slice, at the left edge. Y = 72 less its top row. 0 is blank
        SUBROUTINE
Sign    asl
        asl
        asl
        adc #<Signs             ; carry is clear
        sta tptr
        lda #>Signs
        adc #0
        sta tptr+1
        tya
        clc
        adc ColWLo
        sta wp
        lda ColWHi
        sta wp+1
        ldy #7
.row    lda (tptr),y
        tax
        lda #RAM_PIC
        sta $3E
        txa
        sta (wp),y
        lda curslice
        sta $3F
        dey
        bpl .row
        rts

        SUBROUTINE
Go      sta state               ; begin state A
        lda #0
        sta clock
        rts

; Held: bit 7 is fire now, and bit 6 is fire last time, so $80 is a new press.
        SUBROUTINE
Held    lda btn
        and #$80
        lsr held
        ora held
        and #$C0
        sta held
        rts

; Tell: put the pair of lines A of SL_SAY on the screen. Say: pair A of slice X, which starts with them.
        SUBROUTINE
Tell    ldx #SL_SAY
Say     stx wslice
        jsr Nth
        sta one
        sty one+1
        clc
        adc #24
        bcc .n
        iny
.n
; falls through
Second  sta two                 ; and the second line, at A and Y
        sty two+1
        sta tail
        sty tail+1
        lda #4
        sta whalf
        rts
; Nth: A and Y are where pair A starts.
Nth     tax
        lda #0
        ldy #$F0
.next   dex
        bmi .r
        clc
        adc #48
        bcc .next
        iny
        bne .next               ; always
.r      rts

        SUBROUTINE
; Words: the next half of a line of words, if there is one to draw, and time.
Words   lda whalf
        beq .out
        TIME_LEFT TEXT_TICKS+6
        bcc .out
        dec whalf
        ldx whalf
        ldy #0
        cpx #2
        bcs .first
        ldy #two-one
        txa
        bne .first
        ldy #tail-one
.first  lda one,y
        sta tptr
        lda one+1,y
        sta tptr+1
        lda WordRow,x
        sta trow
        lda WordCol,x
        jmp FarStr
.out    rts
WordRow .byte 74, 74, 67, 67
WordCol .byte 12, 0, 12, 0

        SUBROUTINE
; Read: carry set when this has been up for long enough, or fire says so.
Read    lda clock
        cmp #110
        bcs .r
        cmp #15
        bcc .r
        lda held
        cmp #$80
        beq .r                  ; equal: carry is set
        clc
.r      rts

; Counters: where the two missiles go. They slide along a row and jump to the next.
        SUBROUTINE
Home    lda #$FF                ; no sliding: straight there
        sta xs
        sta xs+1
        rts
Counters
        ldx #1
.each   lda pos,x
        sec
        sbc #1
        bcs .here
        lda #0                  ; card 0 is nowhere
        sta ys,x
        beq .there              ; always
.here
        ldy #$FF
.row    iny                     ; which row,
        sbc #6
        bcs .row
        adc #6                  ; carry is clear: and which card in it
        sta keep
        lda RowBit,y
        sta ys,x
        lda keep
        asl
        asl
        asl
        asl
        adc Side,x
        sta keep                ; where it should be
        sec
        sbc xs,x
        beq .there
        bcs .right
        cmp #$EC                ; under 20 to go?
        bcc .jump
        lda xs,x
        sbc #4                  ; carry is set
        bne .put                ; always
.right  cmp #20
        bcs .jump
        lda xs,x
        adc #4                  ; carry is clear
        bne .put                ; always
.jump   lda keep
.put    sta xs,x
.there  dex
        bpl .each
        bit pair                ; the blue one on the card below as well
        bvc .one
        lda ys+1
        asl
        ora ys+1
        sta ys+1
.one    lda xs
        ldy xs+1
        ldx #2
        bit view                ; two large cards have no counters, but they need the sprites moved
        bvc .place
        lda #BIG_X
        ldy #BIG_X+8
        ldx #0
.place  jsr PosObject
        inx
        tya
        jsr PosObject
        sta WSYNC
        sta HMOVE
        jsr Return
        jsr Return
        sta HMCLR
        rts
RowBit  .byte 2, 4, 8, 16, 32, 64
Side    .byte 34, 40            ; red on the left of a card, blue on the right

        SUBROUTINE
Stir    ldy #11                 ; eleven steps of a 32-bit shift register, ARCANON's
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
        rts
        SUBROUTINE
Tick    lda #5
        ldx #12
        ldy #20
        jmp Noise

