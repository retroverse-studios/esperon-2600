; fortune.inc: the oracle game, the booklet's other use for the cards. The kit's room 1.
;
; You say which card is you, the gentleman or the lady, and hold fire to shuffle all 36.
; They are laid out on the board, and your card is found. The eight cards around it are read
; in four pairs: the one behind you, over you, under you and ahead of you is the thing,
; and the corner next to it gives it its colouring. No card of the eight is left out.
; After that, what next: a phone, all of it again, any card, or the title.
; Each pair has two pages: where the two cards lie on the board, and then both of them large
; with the sentence they make. After the advice comes a page with all four sentences and the advice.
; Your card is always dealt to one of the 16 middle places, so that it has all eight neighbours;
; any of the 16 is as likely, and so is any order of the rest.
;
; deal counts down the columns: 1 more is the card below, and 6 more the card to the right.

F_WHO   = 0                     ; the gentleman or the lady
F_ASK   = 1                     ; think of a question
F_MIX   = 2                     ; fire is held: shuffling
F_DEAL  = 3                     ; one more shuffle from top to bottom
F_READ  = 4                     ; a page at a time
F_LOOK  = 5                     ; any card you like
F_END   = 6                     ; what next?
F_BACK  = 7                     ; back from the QR code
PAGES   = 11
IDLE    = 112                   ; times 64 frames: two minutes

        SUBROUTINE
FoInit  lda state
        cmp #F_BACK
        bne .new
        ldy #35                 ; the cards as they were
.kept   jsr QrGet
        sta deal,y
        dey
        bpl .kept
        jmp End
.new    ldx #0                  ; the cards in order
        txa
        sta idle
.each   sta deal,x
        clc
        adc #6
        cmp #36
        bcc .same
        sbc #35
.same   inx
        cpx #36
        bne .each
        jsr Plain
        lda #28
        sta pos
        lda #29
        sta pos+1
        jsr Home
        lda #SAY_WHO
        jsr Tell
        lda #F_WHO
        jmp Go

        SUBROUTINE
FoStir  STIR
        rts

        SUBROUTINE
FoWork  cmp #0
        bne .under
        jsr Counters
        jmp Words
.under  inc clock
        bne .go
        dec clock
.go     jsr FoStir
        jsr Sound
        jsr Held
        lda btnNew
        lsr
        bcs .leave
        lda state               ; before the shuffle, two minutes with nothing touched bring the title back
        cmp #F_MIX
        bcs .on
        lda joy
        ora btn
        beq .alone
        lda #0
        sta idle
.alone  lda frame
        and #$3F
        bne .on
        inc idle
        lda idle
        cmp #IDLE
        bcs .leave
.on     jsr .play
        jsr All
        jmp Words
.leave  lda #ROOM_MENU
        sta nextroom
        rts

.play   ldx state
        lda FoHi,x
        pha
        lda FoLo,x
        pha
        rts
FoLo    .byte <(Who-1), <(Ask-1), <(Mix-1), <(Deal-1), <(Reading-1), <(Look-1), <(Choose-1)
FoHi    .byte >(Who-1), >(Ask-1), >(Mix-1), >(Deal-1), >(Reading-1), >(Look-1), >(Choose-1)

        SUBROUTINE
Who     lda joyNew              ; left the gentleman, right the lady
        and #$C0
        beq .r
        asl
        lda #27
        adc #0
        sta me
        tax
        inx
        stx pos
        lda #0
        sta pos+1
        jsr Tick
        lda #SAY_ASK
        jsr Tell
        lda #F_ASK
        jmp Go
.r      rts

        SUBROUTINE
Ask     lda held
        cmp #$80
        bne .r
        lda #0
        sta pos
        lda #35
        sta next
        lda #SAY_MIX
        jsr Tell
        lda #F_MIX
        jmp Go
.r      rts

        SUBROUTINE
Mix     lda clock
        and #3
        bne .quiet
        lda #4                  ; a riffle
        ldx #8
        ldy #3
        jsr Noise
.quiet  jsr Shuffle
        lda next                ; round and round while fire is held
        bne .on
        lda #35
        sta next
.on     lda clock
        cmp #30
        bcc .r
        bit held
        bmi .r
        lda #35                 ; and then once more, for you
        sta next
        lda #F_DEAL
        jmp Go
.r      rts

; Shuffle: three goes at putting a card, any of those not done yet, in the last place not done.
        SUBROUTINE
Shuffle jsr .go
        jsr .go
.go     ldx next
        beq .r
        jsr FoStir
        lda #0                  ; as many bits as it takes
.mask   sec
        rol
        cmp next
        bcc .mask
        and rnd
        cmp next
        beq .fits
        bcs .r                  ; too big: again, so that each is as likely
.fits   tay
        ldx next
; falls through
; Swap: the cards in places X and Y.
Swap    lda deal,x
        pha
        lda deal,y
        sta deal,x
        pla
        sta deal,y
        dec next
.r      rts

        SUBROUTINE
Deal    lda next                ; the end is a frame's work of its own
        beq .done
        jmp Shuffle
.done   ldx #36                 ; where are you?
.find   dex
        lda deal,x
        cmp me
        bne .find
        jsr FoStir
        lda rnd                 ; and one of the 16 middle places
        and #3
        sta keep
        lda rnd
        lsr
        lsr
        and #3
        tay
        lda Column,y
        clc
        adc keep
        sta home
        tay
        jsr Swap
        lda home
        jsr PosOf
        sta pos
        lda #10
        ldx #12
        ldy #14
        jsr Noise
        lda #0
        sta page
        lda #SAY_THERE
        jsr Tell
        lda #F_READ
        jmp Go
Column  .byte 7, 13, 19, 25

; PosOf: A = the card's number on the board, 1 to 36 along the rows, for place A of deal.
        SUBROUTINE
PosOf   ldy #0
.col    cmp #6
        bcc .row
        sbc #6
        iny
        bne .col                ; always
.row    sta keep                ; 6 times this, and Y, and 1
        asl
        adc keep
        asl
        sty keep
        sec
        adc keep
        rts

        SUBROUTINE
Reading lda clock
        cmp #8
        bcc .no
        lda held                ; fire or right: on
        cmp #$80
        beq .on
        lda joyNew
        and #$C0
        bmi .on
        beq .no
        lda page                ; left: back
        beq .no
        dec page
        jmp Page
.no     rts
.on     inc page
Page    lda #0                  ; so that no page goes by unread
        sta clock
        jsr Tick
        jsr Plain
        ldx page
        lda PageSign,x
        sta sign
        beq .grey
        tay                     ; each pair has a colour, for its counter and its words
        lda Hues-1,y
        sta hue
        ora #8
        sta ink
        sta upink
        tya
.grey   ldy #72-65
        jsr Sign
        lda page
        bne .some
        sta pos+1
        lda #SAY_THERE
        jmp Tell
.some   cmp #PAGES-2
        bcc .pair
        beq .advice
        cmp #PAGES-1
        beq .all
        lda #0                  ; and that is the end of it
        sta choice
; End: what next?
End     jsr Plain
        lda #SAY_SEND
        clc
        adc choice
        jsr Tell
        lda #F_END
        jmp Go
.all    lda #$20                ; all of it, over the advice
        sta view
        lda #20
        sta todo
.advice lda home                ; from the card ahead
        clc
        adc #6
        tax
        jsr PosOf
        sta pos+1
        lda deal,x
        ldx #SL_ADVICE
        jmp Say
.pair   sbc #0                  ; carry is clear: this is page - 1
        lsr                     ; two pages to each of the four. X the direction, carry which page
        tax
        lda home
        bcs .large
        adc Beside,x            ; where they lie. Carry is clear
        tay
        lda deal,y
        jsr Name
        sta two
        sty two+1
        lda home
        clc
        adc Corner,x
        tay
        lda deal,y
        jsr Name
        sta tail
        sty tail+1
        txa                     ; the directions come after the 36 names
        clc
        adc #36
        jsr Name
        sta one
        sty one+1
        lda #SL_NAMES
        sta wslice
        lda #4
        sta whalf
        lda Two,x
        sta pair
        lda home
        clc
        adc First,x
        jsr PosOf
        sta pos+1
        lda #$FF                ; straight there
        sta xs+1
.r      rts
.large  lda #$C0                ; what the two say together
        sta view
        lda home
        clc
        adc Corner,x
        tay
        lda deal,y
        sta big+1
        lda home
        clc
        adc Beside,x
        tay
        lda deal,y
        sta big
        lda big+1               ; the corner's colouring is the second line of its pair
        ldx #SL_PAIRS
        jsr Say
        lda big
        jsr Nth                 ; and the thing is the first line of the other's
        sta one
        sty one+1
        lda #7                  ; a card turned over
        ldx #8
        ldy #9
        jmp Noise
Hues    .byte PAST_HUE, MIND_HUE, WHY_HUE, NEXT_HUE, TRY_HUE
PageSign .byte 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 0       ; beside the words
Beside  .byte -6, -1, 1, 6      ; behind, over, under, ahead
Corner  .byte -7, 5, -5, 7      ; and the corner after each, going round
First   .byte -7, -1, -5, 6     ; the upper one of the two, or the left one
Two     .byte $60, $21, $21, $60        ; and where the other is from there: below it, or next

; All: the next piece of the page with all of it, if there is one to draw, and time. Five pieces to a
; sentence: its label, the thing in two pieces, and the colouring in two.
        SUBROUTINE
.out    rts
All     lda whalf               ; the two lines at the bottom go first
        bne .out
        lda sign                ; and their sign, because their spaces have wiped it
        beq .page
        ldy #0
        sty sign
        ldy #72-65
        jmp Sign
.page   lda todo
        beq .out
        TIME_LEFT TEXT_TICKS+7
        bcc .out
        lda #20
        sec
        sbc todo
        dec todo
        ldx #$FF
.five   inx                     ; X the sentence, Y the piece
        tay
        sbc #5                  ; carry is set
        bcs .five
        lda PieceCol,y
        sta tcol
        lda PieceLen,y
        sta tlen
        txa
        asl
        asl
        asl
        asl
        adc PieceRow,y
        sta trow
        lda #SL_ALL
        sta wslice
        tya
        bne .words
        txa                     ; the label, and its sign
        pha
        lda trow
        eor #$FF                ; 72 - [trow-2] is 75 more than the opposite of trow less 1
        clc
        adc #75
        tay
        inx
        txa
        jsr Sign
        pla
        asl
        asl
        asl
        adc #<AllWhere
        sta tptr
        lda #>AllWhere
        adc #0
        sta tptr+1
        jmp FarGo
.words  lda Beside,x
        cpy #3
        bcc .card
        lda Corner,x
.card   clc
        adc home
        tax
        lda deal,x
        tax
        lda PieceAt,y
        clc
        adc PairLo,x
        sta tptr
        lda PairHi,x
        adc #0
        sta tptr+1
        jmp FarGo
PieceCol .byte 2, 8, 20, 0, 12
PieceLen .byte 6, 12, 4, 12, 12
PieceRow .byte 4, 4, 4, 11, 11
PieceAt  .byte 0, 0, 12, 16, 28
.c      SET 0
PairLo  REPEAT 36               ; 40 characters to a card
        .byte <[$F000+.c*40]
.c      SET .c+1
        REPEND
.c      SET 0
PairHi  REPEAT 36
        .byte >[$F000+.c*40]
.c      SET .c+1
        REPEND

; Name: A and Y are where line A of SL_NAMES is, 24 characters each. X is kept.
        SUBROUTINE
Name    stx keep
        pha
        lsr
        jsr Nth                 ; two lines to a pair
        tax
        pla
        lsr
        txa
        bcc .even
        adc #23                 ; carry is set
        bcc .even
        iny
.even   ldx keep
        rts

; Plain: the board, with you on it and nothing else.
        SUBROUTINE
Plain   lda #$80
        sta view
        lda #$20
        sta pair
        lda #0
        sta todo
        sta sign
        sta pos+1
        lda #BLUE
        sta hue
        lda #DOES
        sta ink
        lda #TELLS
        sta upink
        rts

; Choose: left and right through the four, and fire.
        SUBROUTINE
Choose  lda clock
        cmp #8
        bcc .r
        lda held
        cmp #$80
        beq .go
        lda joyNew
        and #$C0
        beq .r
        asl
        lda choice
        bcc .left
        adc #0                  ; one more, which is the carry
        bcc .put                ; always
.left   adc #3
.put    and #3
        sta choice
        jsr Tick
        jmp End
.go     ldx choice
        beq .phone
        dex
        beq .again
        dex
        beq .look
        lda #ROOM_MENU
        sta nextroom
.r      rts
.phone  lda #ROOM_QR
        sta nextroom
        rts
.again  lda #F_READ
        sta state
        lda #PAGES-1
        sta page
        jmp Page
.look   lda home
        sta at
        jsr PosOf
        sta pos+1
        lda #DOES
        sta upink
        lda #SAY_LOOK
        jsr Tell
        lda #F_LOOK
        jmp Go

        SUBROUTINE
Look    lda held
        cmp #$80
        bne .stick
        lda clock
        cmp #15
        bcc .r
        jmp End
.stick  lda joyNew
        beq .r
        lda at                  ; X = the row it is in
.mod    cmp #6
        bcc .row
        sbc #6
        bcs .mod                ; always
.row    tax
        lda joyNew
        asl
        bcs .right
        asl
        bcs .left
        asl
        bcs .down
        cpx #0
        beq .r
        ldx #$FF
        bne .by                 ; always
.down   cpx #5
        beq .r
        ldx #1
        bne .by                 ; always
.left   ldx #$FA
        dc.b $2C                ; skip the next two bytes
.right  ldx #6
.by     txa
        clc
        adc at
        cmp #36                 ; off the side, either way
        bcs .r
        sta at
        tax
        jsr PosOf
        sta pos+1
        jsr .tick
        lda #TELLS
        sta ink
        sta upink
        lda deal,x
        ldx #SL_MEAN
        jmp Say
.tick   txa
        pha
        jsr Tick
        pla
        tax
.r      rts

        include "signs.inc"
        ALIGN 256               ; eight tables of 36, and none may cross a page: Large has no cycle for it
        ds 4
        include "bigptr.inc"
