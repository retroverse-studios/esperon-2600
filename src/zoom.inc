; zoom.inc: two large cards, the first upper left and the one beside it lower right.
;
; In place of the board when bit 6 of view is on. A picture is 24 dots by 26 rows of two lines, three
; sprites side by side: two close copies of the first with the second between them, the first
; written again while the second is being drawn. Each row has a colour of its own. The card behind
; is the playfield, which repeats in the other half of the screen, where it is painted
; in the table's colour. tools/large.py has the pictures; Counters puts the sprites in place before the frame.
; It is all in the fixed slice, because the pictures are in two others.

BIG_X   = 44                    ; the first picture's left edge, before PosObject's own offset

; Large: 8 pointers' worth of card X, and its slice in the window. 77 cycles with the call
        SUBROUTINE
Large   lda BigL0,x
        sta ptr
        lda BigH0,x
        sta ptr+1
        lda BigL1,x
        sta ptr+2
        lda BigH1,x
        sta ptr+3
        lda BigL2,x
        sta ptr+4
        lda BigH2,x
        sta ptr+5
        lda BigL3,x
        sta ptr+6
        lda BigH3,x
        sta ptr+7
        cpx #18
        lda #SL_BIG
        adc #0                  ; carry is set from card 18
        sta $3F
        rts

        SUBROUTINE
Zoom    lda #SL_FORTUNE         ; where the pointers are
        sta $3F
        ldx big
        ldy #TABLE
        lda #0
        sta CTRLPF              ; the right half of the playfield repeats the left
        sta PF0
        sta WSYNC
        sta NUSIZ1
        sta WSYNC               ; the table begins where the board's does
        sta WSYNC
        sty COLUBK
        sty COLUPF
        lda #1
        sta NUSIZ0              ; two copies, 16 dots between them
        lda #$03                ; dots 40 to 71
        sta PF1
        lda #$3F
        sta PF2
        jsr Large
        ldy #27                 ; 28 rows: the first and the last are blank
        ldx #55
        sta WSYNC
.first  sta WSYNC
        lda (ptr),y             ; 5
        sta GRP0                ; 8
        lda (ptr+2),y           ; 13
        sta GRP1                ; 16
        lda (ptr+6),y           ; 21
        sta COLUP0              ; 24
        sta COLUP1              ; 27
        lda #CARD               ; 29
        sta COLUPF              ; 32: before the card
        lda (ptr+4),y           ; 37
        dex                     ; 39
        sta GRP0                ; 42: while the second sprite is drawn
        lda #TABLE              ; 44
        nop                     ; 46
        sta COLUPF              ; 49: after it
        txa                     ; 51
        lsr                     ; 53
        tay                     ; 55
        cpx #$FF                ; 57
        bne .first              ; 60
        IF >.first != >*
            ECHO "the first large card's loop crosses a page, at", .first
            ERR
        ENDIF
        sta WSYNC               ; ---- the table between the two
        lda #SL_FORTUNE
        sta $3F
        lda #$C0                ; dots 88 to 119
        sta PF0
        lda #$FC
        sta PF1
        lda #0
        sta PF2
        ldx big+1
        jsr Large               ; into the second line
        sta WSYNC
        lda #$F0                ; 2: the sprites 48 dots to the right, by a late HMOVE,
        sta HMP0                ; 5: which leaves no black mark, and adds 8 to the left
        lda #$00                ; 7
        sta HMP1                ; 10
        lda #$80                ; 12
        sta HMM0                ; 15
        sta HMM1                ; 18
        sta HMBL                ; 21
        jsr Return              ; 33
        jsr Return              ; 45
        nop                     ; 47
        nop                     ; 49
        nop                     ; 51
        sta RESP0               ; 54
        sta RESP1               ; 57
        bit kt                  ; 60
        nop
        nop
        nop
        nop
        nop                     ; 70
        sta HMOVE               ; 73
        ldy #27
        ldx #55
        jsr Return
        sta WSYNC
.second sta WSYNC
        lda (ptr),y             ; 5
        sta GRP0                ; 8
        lda (ptr+2),y           ; 13
        sta GRP1                ; 16
        lda (ptr+6),y           ; 21
        sta COLUP0              ; 24
        sta COLUP1              ; 27
        lda (ptr+4),y           ; 32
        sta kt                  ; 35
        dex                     ; 37
        lda #CARD               ; 39
        sta COLUPF              ; 42: after the left half's, and before the card
        txa                     ; 44
        lsr                     ; 46
        tay                     ; 48
        lda kt                  ; 51
        nop                     ; 53
        nop                     ; 55
        sta GRP0                ; 58
        lda #TABLE              ; 60
        nop                     ; 62
        sta COLUPF              ; 65: after it
        cpx #$FF                ; 67
        bne .second             ; 70
        IF >.second != >*
            ECHO "the second large card's loop crosses a page, at", .second
            ERR
        ENDIF
        sta WSYNC               ; ---- the sprites to where the board leaves them, as after the dice
        lda #$A0                ; 2
        sta HMP0                ; 5
        lda #$90                ; 7
        sta HMP1                ; 10
        lda #$80                ; 12
        sta HMM0                ; 15
        sta HMM1                ; 18
        jsr Return              ; 30
        sta RESP0               ; 33
        nop                     ; 35
        sta RESP1               ; 38
        lda #SL_BOARD           ; 40
        sta $3F                 ; 43
        jsr Return              ; 55
        jsr Return              ; 67
        bit kt                  ; 70
        sta HMOVE               ; 73
        jmp Below

; The page of words': where each band ends, and its colour.
BandEnd .byte 0, 6, 15, 30, 46, 62      ; from the bottom: something to try, in two, and next, why, mind and past
BandInk .byte NEXT_HUE+8, WHY_HUE+8, MIND_HUE+8, PAST_HUE+8
