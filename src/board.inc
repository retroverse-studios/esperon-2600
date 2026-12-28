; board.inc: the board, and the dice over the middle of it.
;
; Six cards across are the kit's two sprites, three copies of each, 16 dots apart.
; The cards behind them are the playfield, which repeats every 16 dots all the way
; across the screen. It is painted in the table's own colour and changes to the cards' in
; the gap before the first card, and back in the gap after the sixth, on every line.
; The counters are the two missiles, under the pictures.
;
; 128 lines: 1 that moves the sprites 2 dots right, some table, 6 rows of 20, and 1 that
; moves them back. A row is 2 lines of table, 13 of picture, and 5 for the counters.
; The dice take the place of the third row and the fourth.

TABLE   = $00
CARD    = $0E
INK_A   = $00
INK_B   = $42
RED     = $44
BLUE    = $84
TELLS   = $0E                   ; words that tell you something, and words about the stick and fire. tools/ink.py has the rule
DOES    = $1C
PAST_HUE = $94                  ; a reading's five parts: the counter's colour, on a white card. The words are 8 brighter
MIND_HUE = $64
WHY_HUE = $24
NEXT_HUE = $C4
TRY_HUE = $04
DICE    = $0E

        MAC LO                  ; column {1} of row X of a shuffled board: 11 cycles,
        ldy deal+{1}*6,x
        lda CardLo,y
        sta ptr+{1}*2
        ENDM
        MAC HI                  ; and 7
        lda CardHi,y
        sta ptr+{1}*2+1
        ENDM

        SUBROUTINE
Board   lda #$E0                ; 2 dots right
        sta HMP0
        sta HMP1
        lda #0
        sta CTRLPF              ; the right half of the playfield repeats the left
        ldx #0
        stx krow
        sta COLUPF              ; black, while they move: an HMOVE leaves a black mark at the left
        ldy #TABLE
        sta WSYNC
        sta HMOVE
        lda #$70
        sta PF0
        lda #$EE
        sta PF1
        lda #$77
        sta PF2
        jsr Return
        sta HMCLR
        sta WSYNC
        sty COLUBK
        sty COLUPF              ; 6
        bit view                ; 9
        bpl .square             ; 11
                                ; a shuffled board: the first row's pictures. 108
        LO 0
        HI 0
        LO 1
        HI 1
        LO 2
        HI 2
        LO 3
        HI 3
        LO 4
        HI 4
        LO 5
        HI 5                    ; 119, which is 43 into the next line
        jmp Row
.square sta WSYNC

Row                             ; ---- the table, 2 lines. The last line before it runs over into them
        lda #0
        sta ENAM0
        sta ENAM1               ; 8
        lda #6                  ; three copies, 16 dots between them
        sta NUSIZ0
        sta NUSIZ1              ; 16
        lda InkA,x
        sta COLUP0
        lda InkB,x
        sta COLUP1              ; 30
        bit view                ; a shuffled board has its pictures by now
        bmi .ready
.k      SET 0
        REPEAT 6
        lda PicLo+.k*6,x
        sta ptr+.k*2
.k      SET .k+1
        REPEND                  ; 72
        lda PicHi,x             ; 76: into the second line
        sta ptr+1
        sta ptr+3
        sta ptr+5
        sta ptr+7
        sta ptr+9
        sta ptr+11
.ready  ldy #12
        ldx #CARD
        jmp .pic

        ALIGN 256
.pic    sta WSYNC               ; ---- the pictures, 13 lines
        lda (ptr),y             ; 5
        sta GRP0                ; 8
        lda (ptr+2),y           ; 13
        sta GRP1                ; 16
        lda (ptr+8),y           ; 21
        sta kt                  ; 24
        lda (ptr+4),y           ; 29
        stx COLUPF              ; 32: in the gap before the first card
        bit kt                  ; 35
        sta GRP0                ; 38: each of these lands between two copies
        lda (ptr+6),y           ; 43
        sta GRP1                ; 46
        lda kt                  ; 49
        sta GRP0                ; 52
        lda (ptr+10),y          ; 57
        sta GRP1                ; 60
        lda #TABLE              ; 62
        sta COLUPF              ; 65: in the gap after the last
        dey                     ; 67
        bpl .pic                ; 70

        sta WSYNC               ; ---- a line to change over
        lda #0                  ; 2
        sta GRP0                ; 5
        sta GRP1                ; 8
        lda #$20                ; 10: one copy, and missiles 4 dots wide
        sta NUSIZ0              ; 13
        lda pair                ; 16: the blue one may mark two cards
        sta NUSIZ1              ; 19
        lda #RED                ; 21
        sta COLUP0              ; 24
        lda #BLUE               ; 26
        sta COLUP1              ; 29
        stx COLUPF              ; 32
        bit view                ; 35
        bmi Shuffled            ; 37
        jsr Return              ; 49
        bit kt                  ; 52
        nop                     ; 54
        nop                     ; 56
        nop                     ; 58
        ldy #4                  ; 60
        lda #TABLE              ; 62
        sta COLUPF              ; 65
.foot   sta WSYNC               ; ---- the counters, 4 lines
        lda en0                 ; 3
        sta ENAM0               ; 6
        lda en1                 ; 9
        sta ENAM1               ; 12
        jsr Return              ; 24
        bit kt                  ; 27
        nop                     ; 29
        stx COLUPF              ; 32
        jsr Return              ; 44
        jsr Return              ; 56
        nop                     ; 58
        nop                     ; 60
        lda #TABLE              ; 62
        sta COLUPF              ; 65
        dey                     ; 67
        bne .foot               ; 70
        IF >.pic != >*
            ECHO "the board's kernel crosses a page"
            ERR
        ENDIF

        lsr en0                 ; the next row's turn to have a counter
        lsr en1
        inc krow
        ldx krow
        cpx #6
        beq .below
        cpx #2
        bne .row
        lda view
        beq .row
        jmp Throwing
.below  jmp Below
.row    jmp Row

; The same foot when the cards are shuffled. It is also the only time there is to look up the
; next row's six pictures, 18 cycles each.
        SUBROUTINE
Shuffled                        ; 38
        inc krow                ; 43
        ldx krow                ; 46
        LO 0                    ; 57
        bit kt                  ; 60
        lda #TABLE              ; 62
        sta COLUPF              ; 65
        HI 0                    ; 72
        sta WSYNC               ; ---- 1
        lda en0                 ; 3
        sta ENAM0               ; 6
        lda en1                 ; 9
        sta ENAM1               ; 12
        lda hue                 ; 15: the pair's own colour, before its counter is drawn
        sta COLUP1              ; 18
        bit kt                  ; 21
        nop                     ; 23
        nop                     ; 25
        nop                     ; 27
        lda #CARD               ; 29
        sta COLUPF              ; 32
        bit kt                  ; 35
        nop                     ; 37
        nop                     ; 39
        LO 2                    ; 50
        HI 2                    ; 57
        bit kt                  ; 60
        lda #TABLE              ; 62
        sta COLUPF              ; 65
        sta WSYNC               ; ---- 2
        lsr en0                 ; 5
        lsr en1                 ; 10
        LO 3                    ; 21
        nop                     ; 23
        nop                     ; 25
        nop                     ; 27
        lda #CARD               ; 29
        sta COLUPF              ; 32
        HI 3                    ; 39
        LO 4                    ; 50
        HI 4                    ; 57
        bit kt                  ; 60
        lda #TABLE              ; 62
        sta COLUPF              ; 65
        sta WSYNC               ; ---- 3
        LO 5                    ; 11
        HI 5                    ; 18
        bit kt                  ; 21
        nop                     ; 23
        nop                     ; 25
        nop                     ; 27
        lda #CARD               ; 29
        sta COLUPF              ; 32
        LO 1                    ; 43
        HI 1                    ; 50
        bit kt                  ; 53
        bit kt                  ; 56
        nop                     ; 58
        nop                     ; 60
        lda #TABLE              ; 62
        sta COLUPF              ; 65
        sta WSYNC               ; ---- 4
        jsr Return              ; 12
        jsr Return              ; 24
        bit kt                  ; 27
        lda #CARD               ; 29
        sta COLUPF              ; 32
        jsr Return              ; 44
        jsr Return              ; 56
        nop                     ; 58
        nop                     ; 60
        lda #TABLE              ; 62
        sta COLUPF              ; 65
        cpx #6                  ; 67
        beq Below               ; 69
        sta WSYNC               ; the looking up is done, so there is a whole line to spare
        sta WSYNC
        jmp Row

Below    sta HMCLR
        ldy #0                  ; ---- as the kit wants it: its sprites 2 dots back, and its colours
        sty ENAM0
        sty ENAM1
        lda #$20
        sta HMP0
        sta HMP1
        sta WSYNC
        sta WSYNC
        sta WSYNC
        sta HMOVE
        lda #0
        sta COLUBK              ; the table ends
        sta PF0
        sta PF1
        sta PF2
        sta ENAM0
        sta ENAM1
        lda #6
        sta NUSIZ0
        sta NUSIZ1
        lda #$10
        sta CTRLPF
        sta WSYNC
        jmp GaGive

; The dice: 40 lines, in place of two rows of cards.
        SUBROUTINE
Throwing
        sta WSYNC
        lda #0                  ; 2
        sta ENAM0
        sta ENAM1               ; 8
        lda #5                  ; one each, twice as wide
        sta NUSIZ0
        sta NUSIZ1              ; 16
        lda #DICE
        sta COLUP0
        sta COLUP1              ; 24
        ldx #>Dice
        stx ptr+1
        stx ptr+3               ; 32
        lda dlo
        sta ptr
        sta RESP0               ; 41
        lda dlo+1
        sta ptr+2               ; 47
        ldy #11
        nop
        sta RESP1               ; 54
        sta WSYNC
        lsr en0                 ; two rows are not drawn
        lsr en0
        lsr en1
        lsr en1
.die    lda (ptr),y             ; 12 rows of 3 lines
        tax
        lda (ptr+2),y
        sta WSYNC
        stx GRP0
        sta GRP1
        sta WSYNC
        sta WSYNC
        dey
        bpl .die
        lda #0                  ; the sprites back where the cards want them
        sta WSYNC
        sta GRP0                ; 3
        sta GRP1                ; 6
        lda #$A0                ; 8: 2 dots right of the kit's place, for a late HMOVE,
        sta HMP0                ; 11: which leaves no black mark, and adds 8 to the left
        lda #$90                ; 13
        sta HMP1                ; 16
        lda #$80                ; 18: the counters stay
        sta HMM0                ; 21
        sta HMM1                ; 24
        nop                     ; 26
        nop                     ; 28
        nop                     ; 30
        sta RESP0               ; 33
        nop                     ; 35
        sta RESP1               ; 38
        ldx #4                  ; 40
        stx krow                ; 43
        jsr Return              ; 55
        jsr Return              ; 67
        bit kt                  ; 70
        sta HMOVE               ; 73
        jmp Row                 ; 76

InkA    .byte INK_A, INK_B, INK_A, INK_B, INK_A, INK_B
InkB    .byte INK_B, INK_A, INK_B, INK_A, INK_B, INK_A
.c      SET 0
PicLo   REPEAT 6
.r      SET 0
        REPEAT 6
        .byte <[[[.r%3]*6+.c]*13]
.r      SET .r+1
        REPEND
.c      SET .c+1
        REPEND
PicHi   .byte >Pics0, >Pics0, >Pics0, >Pics1, >Pics1, >Pics1
.c      SET 0
CardLo  REPEAT 36               ; the same by the card's number
        .byte <[[.c%18]*13]
.c      SET .c+1
        REPEND
.c      SET 0
CardHi  REPEAT 36
        .byte >[Pics0+[.c/18]*256]
.c      SET .c+1
        REPEND
        IF >CardLo != >[CardHi+35]
            ECHO "the pictures' addresses cross a page"
            ERR
        ENDIF
        include "pics.inc"
        ALIGN 256
        include "dice.inc"
