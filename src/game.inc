; game.inc: the title, and the Game of Hope, after the old rules. The kit's room 0.
;
; Hold fire to shake the dice, and let go to throw. Move by either die or by both, and
; the card it stops on may cost marks, pay some, send it somewhere or hold it there.
; The Anchor, 35, takes the pot, but only from the front: a throw past the last card is
; walked back. What each card does is in words/cards.txt.
; RESET goes back to the title at any time.

S_TITLE = 0
S_TURN  = 1                     ; whose turn it is
S_SHAKE = 2                     ; fire is held
S_THROW = 3                     ; the dice are down, or nearly
S_PICK  = 9                     ; the left one, both, or the right one
S_WALK  = 4
S_CARD  = 5                     ; what the card says
S_HEART = 6                     ; the gentleman or the lady
S_PAUSE = 7                     ; something else is said, and then it is the other's turn
S_OVER  = 8

STAKE   = 6                     ; marks each, to begin a game
PURSE   = 16                    ; and what each has to begin with
LAST    = 36

        SUBROUTINE
GaInit  lda rnd                 ; when fire is let go decides the rest
        eor #$5A
        sta rnd
        lda rnd+2
        eor #$C3
        sta rnd+2
; falls through
Title   lda #0
        sta view
        lda #$20
        sta pair
        lda #1
        sta pos
        sta pos+1
        lda #WORDS
        sta ink
        jsr Home
        jsr Players
        lda #S_TITLE
        jmp Go
Players lda menu
        clc
        adc #SAY_FORTUNE
        jsr Tell
        bit frame               ; the upper line takes turns with how it works
        bpl .r
        lda #SAY_HOW
        jsr Nth
        sta one
        sty one+1
.r      rts

        SUBROUTINE
GaWork  cmp #0
        bne .under
        jsr Counters            ; before the picture: what it shows
        lda state               ; whose turn it is: that one blinks
        cmp #S_TURN
        beq .blink
        cmp #S_PICK
        bne .steady
.blink  lda frame
        and #$10
        beq .steady
        ldx who
        lda #0
        sta ys,x
.steady
        jsr Dice2
        jmp Words
.under  inc clock               ; after it: the game's thinking
        bne .go
        dec clock               ; it stops at 255
.go     jsr Stir
        jsr Sound
        lda btnNew
        lsr
        bcc .play
        jsr Title
.play   jsr Play
        jmp Words

        SUBROUTINE
TellAnd jsr Tell
        lda #<line
        sta two
        sta tail
        lda #0
        sta two+1
        sta tail+1
        ldx two_up              ; YOU and ESPERON, or RED and BLUE
        beq .start
        ldx #24
.start  ldy #0
.copy   lda Purses,x
        sta line,y
        inx
        iny
        cpy #24
        bne .copy
        lda purse
        ldx #4
        jsr number
        lda purse+1
        ldx #15
        jsr number
        lda pot
        ldx #22
number  ldy #0                  ; A as two digits, at line+X
.ten    cmp #10
        bcc .units
        sbc #10
        iny
        bne .ten                ; always
.units  ora #$30
        sta line+1,x
        tya
        beq .r                  ; no 0 in front
        ora #$30
        sta line,x
.r      rts
Purses  .byte "YOU    ESPERON    POT   "
        .byte "RED       BLUE    POT   "
        SUBROUTINE
Play    jsr Held
        ldx state
        lda PlayHi,x
        pha
        lda PlayLo,x
        pha
        rts
PlayLo  .byte <(Titled-1), <(Turn-1), <(Shake-1), <(Throw-1), <(Walk-1), <(Card-1), <(Heart-1), <(Pause-1), <(Over-1), <(Pick-1)
PlayHi  .byte >(Titled-1), >(Turn-1), >(Shake-1), >(Throw-1), >(Walk-1), >(Card-1), >(Heart-1), >(Pause-1), >(Over-1), >(Pick-1)

; Robot: Z clear if it is ESPERON's turn.
        SUBROUTINE
Robot   lda two_up
        eor #1
        and who
        rts

        SUBROUTINE
Titled  lda joyNew
        and #$C0
        beq .same
        asl                     ; right: the next. Left: the one before
        lda menu
        bcs .up
        sbc #0                  ; carry is clear: take 1
        bpl .set
        lda #2
        bne .set                ; always
.up     adc #0                  ; carry is set: add 1
        cmp #3
        bne .set
        lda #0
.set    sta menu
        jsr Tick
        jsr Players
.same   lda joyNew
        and #$20                ; down
        beq .turn
        lda #ROOM_HOW
        sta nextroom
        rts
.turn   lda frame
        and #$7F
        bne .fire
        jsr Players
.fire   lda held
        cmp #$80
        bne .r
        ldx menu
        dex
        bpl .game
        lda #1                  ; to the fortune, the kit's room 1
        sta nextroom
        rts
.game   stx two_up
        lda #0
        sta who
Match   lda #PURSE
        sta purse
        sta purse+1
        lda #0
        sta pot
Game    ldx #1                  ; both pay in. Somebody with nothing left ends the match, and there is a new one
.stake  lda purse,x
        beq Match
        dex
        bpl .stake
        ldx #1
.pay    lda #1
        sta pos,x
        lda #0
        sta stuck,x
        lda #STAKE
        jsr Give
        dex
        bpl .pay
        jsr Home
        jmp Turned
.r      rts

; Give: player X pays A marks into the pot, or all there are. Take: the pot pays them.
        SUBROUTINE
Give    cmp purse,x
        bcc .some
        lda purse,x
.some   sta keep
        clc
        adc pot
        sta pot
        lda purse,x
        sec
        sbc keep
        sta purse,x
        rts
Take    cmp pot
        bcc .some2
        lda pot
.some2  sta keep
        clc
        adc purse,x
        sta purse,x
        lda pot
        sec
        sbc keep
        sta pot
        rts

        SUBROUTINE
Next    lda who                 ; the other's turn
        eor #1
        sta who
Turned  ldx who
        lda stuck,x
        beq .free
        jsr Robot
        beq .h
        lda #1
.h      clc
        adc #SAY_HELD
        bne .say                ; always
.free   lda two_up
        asl
        ora who
        clc
        adc #SAY_YOU
.say    jsr TellAnd
        lda #S_TURN
        jmp Go

        SUBROUTINE
Turn    jsr Robot
        bne .robot
        lda held
        cmp #$80
        beq .shake
        rts
.robot  lda clock
        cmp #45
        bcc .r
.shake  lda #1
        sta view
        lda #S_SHAKE
        jmp Go
.r      rts

        SUBROUTINE
Shake   lda clock
        and #7
        bne .quiet
        lda #6                  ; a rattle
        ldx #8
        ldy #7
        jsr Noise
.quiet  lda clock
        cmp #10
        bcc .r
        jsr Robot
        bne .robot
        bit held
        bpl .throw
        rts
.robot  lda clock
        cmp #40
        bcc .r
.throw  lda #$FF                ; nobody knows yet
        sta die
        sta die+1
        lda #S_THROW
        jmp Go
.r      rts

; The dice. Three random bits each, and again in the next frame if they say 6 or 7.
        SUBROUTINE
Throw   ldx #1
.each   lda die,x
        bpl .known
        lda rnd,x
        and #7
        cmp #6
        bcs .known
        sta die,x
.known  lda clock
        cmp Lands,x
        bne .no
        stx keep
        lda #10
        ldy Knock,x
        ldx #8
        jsr Noise
        ldx keep
.no     dex
        bpl .each
        lda clock
        cmp #85
        bcc .r
        lda die
        ora die+1
        bmi .r                  ; not once in many millions of throws
        lda #0
        sta view
        sta hop
        ldx who
        lda pos,x
        sta from
        lda stuck,x
        beq .move
        lda die
        cmp die+1
        bne .stay
        lda #0
        sta stuck,x
.move   jsr Robot
        bne .robot
        lda #1                  ; both, unless the player says otherwise
        sta which
        jsr Offer
        lda #S_PICK
        jmp Go
.robot  lda #SAY_ESP
        jsr TellAnd
        jsr Best
        lda #0
        sta turned
        lda #1
        sta dirn
        lda #S_WALK
        jmp Go
.stay   dec stuck,x
        beq .last
        lda #SAY_STUCK
        dc.b $2C                ; skip the next two bytes
.last   lda #SAY_LAST
        jsr TellAnd
        lda #S_PAUSE
        jmp Go
.r      rts

; Steps: A = how far choice X goes: 0 the left die, 1 both, 2 the right one.
        SUBROUTINE
Steps   lda die
        cpx #1
        bcc .one
        beq .both
        lda die+1
.one    clc
        adc #1
        rts
.both   adc die+1               ; carry is set
        adc #1
        rts

; Dest: A = the card A steps on from `from`, and turned.
Dest    ldx #0
        clc
        adc from
        cmp #LAST+1
        bcc .in
        eor #$FF                ; 72 less A
        adc #LAST*2             ; carry is set
        inx
.in     stx turned
        rts

; Best: ESPERON's choice, in left. The Anchor if it can, and then whatever ends furthest on, not held.
Best    ldx #2
        stx which
        lda #0
        sta third
.each   ldx which
        jsr Steps
        pha
        jsr Dest
        tay
        lda GoTo,y
        beq .here
        bpl .worth              ; it is sent there
        cmp #D_WIN
        bne .wait
        lda turned
        bne .here
        lda #$FF
        bne .worth              ; always
.wait   tya
        cpy #24                 ; the Heart is as good as 28
        beq .worth
        sec
        sbc #8
        bcs .worth              ; always
.here   tya
.worth  tay
        pla
        cpy third
        bcc .no
        sty third
        sta left
.no     dec which
        bpl .each
        rts

; Offer: the counter stands where this choice would put it, and the words say which card and how far.
        SUBROUTINE
Offer   ldx which
        jsr Steps
        sta left
        jsr Dest
        ldx who
        sta pos,x
        sec
        sbc #1
        ldx #SL_CARDS           ; its name
        jsr Say
        ldy #23
.copy   lda Choice,y
        sta line,y
        dey
        bpl .copy
        lda die
        clc
        adc #1
        ldx #0
        jsr number
        lda die+1
        clc
        adc #1
        ldx #6
        jsr number
        lda left
        ldx #18
        jsr number
        lda #<line
        ldy #0
        jmp Second
Choice  .byte "   AND  . < ",$5B,$5C,"OVE    >  "  ; the font's wide M

        SUBROUTINE
Pick    lda joyNew
        and #$C0
        beq .same
        asl
        lda which
        bcs .up
        sbc #0                  ; carry is clear: take 1
        bpl .set
        lda #2
        bne .set                ; always
.up     adc #0                  ; carry is set: add 1
        cmp #3
        bne .set
        lda #0
.set    sta which
        jsr Tick
        jmp Offer
.same   lda held
        cmp #$80
        bne .r
        lda #0                  ; it is there already
        sta left
        lda #S_WALK
        jmp Go
.r      rts
Lands   .byte 28, 40            ; the frame each die is down
Knock   .byte 10, 14

; One card at a time. Past the last, it turns round.
        SUBROUTINE
Walk    lda clock
        ldy hop
        cmp Pace,y
        bcs .step
        rts
.step
        lda #0
        sta clock
        lda left
        beq .there
        dec left
        ldx who
        lda pos,x
        cmp #LAST
        bne .on
        ldy hop
        bne .on
        ldy #$FF
        sty dirn
        iny
        iny
        sty turned
.on     clc
        adc dirn
        sta pos,x
        lsr                     ; a note for each, higher as it goes
        eor #$1F
        tay
        lda #5
        ldx #12
        jmp Noise
.there  lda hop
        beq .card
        lda #S_PAUSE
        jmp Go
.card   ldx who                 ; whoever is held here is free now
        lda pos,x
        pha
        txa
        eor #1
        tax
        pla
        cmp pos,x
        bne .alone
        ldy #0
        sty stuck,x
.alone  sec
        sbc #1
        ldx #SL_CARDS           ; what the card says
        jsr Say
        lda #S_CARD
        jsr Go
        ldx who                 ; and what it does
        ldy pos,x
        lda Pay,y
        beq .free
        bmi .cost
        jsr Take
        lda #4
        ldy #8
        bne .ring               ; always
.cost   eor #$FF
        clc
        adc #1
        jsr Give
        lda #7
        ldy #28
.ring   tax
        lda #12
        jmp Noise
.free   lda GoTo,y
        cmp #D_WAIT
        bcc .r
        beq .held
        cmp #D_HEART
        beq .heart
        lda turned              ; the Anchor
        bne .back
        lda #255
        jsr Take
        lda two_up
        asl
        ora who
        clc
        adc #SAY_WINYOU
        jsr TellAnd
        lda #S_OVER
        jmp Go
.back   lda #SAY_BACK
        jmp Tell
.held   lda #2
        sta stuck,x
        lda #10
        ldx #7
        ldy #30
        jmp Noise
.heart  lda #SAY_PICK
        jsr Tell
        lda #S_HEART
        jmp Go
.r      rts
Pace    .byte 7, 4

        SUBROUTINE
Card    jsr Read                ; long enough to read it, or fire
        bcc .r
        ldx who
        ldy pos,x
        lda GoTo,y
        beq .next
        bmi .next
        bpl .send
.next   jmp Next
; Send: to card A, a step at a time but quickly.
.send   ldx who
Send    ldy #1
        sty hop
        sty dirn
        sec
        sbc pos,x
        bcs .on
        ldy #$FF
        sty dirn
        eor #$FF
        adc #1                  ; carry is clear
.on     sta left
        lda #S_WALK
        jmp Go
.r      rts

        SUBROUTINE
Heart   jsr Robot
        bne .robot
        lda joyNew              ; left to the gentleman, right to the lady
        and #$C0
        beq .r
        asl
        lda #28
        adc #0
        bne .go                 ; always
.robot  lda clock
        cmp #70
        bcc .r
        lda rnd
        lsr
        lda #28
        adc #0
.go     ldx who
        jmp Send
.r      rts

        SUBROUTINE
Pause   jsr Read
        bcc .r
        jmp Next
.r      rts

        SUBROUTINE
Over    lda clock               ; three rising notes
        cmp #36
        bcs .done
        ldx #2
.note   cmp When,x
        beq .play
        dex
        bpl .note
.r      rts
.play   ldy Tune,x
        lda #12
        ldx #4
        jmp Noise
.done   lda held
        cmp #$80
        bne .r
        lda who                 ; whoever lost goes first
        eor #1
        sta who
        jmp Game
When    .byte 1, 13, 25
Tune    .byte 23, 18, 15

; ------------------------------------------------------------------ what is seen
; Dice2: the pictures of the dice: tumbling, or as they fell.
        SUBROUTINE
Dice2   ldx #1
.each   ldy #0                  ; how far up
        lda state
        cmp #S_THROW
        bne .roll
        lda clock
        cmp Lands,x
        bcs .down
.roll   lda frame
        lsr
        clc
        adc Ahead,x
        and #7
        tay
        lda Bounce,y
        sta keep
        lda frame               ; any face: a new one every fourth frame
        lsr
        lsr
        clc
        adc Ahead,x
        and #7
        tay
        lda Faces,y
        ldy keep
        jmp .put
.down   lda die,x
        bpl .put
        lda #0
.put    sty keep
        tay
        lda DieLo,y
        sec
        sbc keep
        sta dlo,x
        dex
        bpl .each
        rts
Ahead   .byte 0, 3
Bounce  .byte 0, 1, 2, 3, 3, 2, 1, 0
Faces   .byte 2, 5, 0, 3, 1, 4, 5, 2
DieLo   .byte 4, 17, 30, 43, 56, 69 ; Dice begins 4 bytes into its page

; ------------------------------------------------------------------ small things
        include "does.inc"
