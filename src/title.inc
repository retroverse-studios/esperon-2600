; title.inc: the title screen, the kit's room 0. A fox on the harbour wall, with a letter that is already open.
;
; Left and right choose a fortune, a game for one or a game for two. Down is how it works. Fire sends a rainbow
; through the picture, and begins. There are six whole pictures, for the eyes and the tail, each in a slice of its
; own with a copy of the kernel in front of it, in the same place: so the kernel can change slices as it runs.
; tools/title.py draws them. A picture is 63 rows, and the kit draws the two lines of words under it.

TI_PICS = 6
TI_SAY_FRAMES = 200             ; how long a line of words stays
TI_RAIN = 40                    ; frames after fire before the light goes
TIP     = $F100                 ; the picture: 12 strips of 64 bytes

; Over the game's line of numbers, which is not on this screen.
zc      = line                  ; the colour of each three rows
tlight  = line+TI_ZONES         ; how many of them are lit, from the ground up
tmode   = tlight+1              ; 0, or frames since fire
tsay    = tlight+2              ; the line of words
twait   = tlight+3              ; and for how long it has been up
tstep   = tlight+4              ; the look,
tlook   = tlight+5              ; and the frames it has left
teye    = tlight+6
ttick   = tlight+7
tslice  = tlight+8              ; the slice of the picture
        IF tslice >= line+36
            ECHO "the title's variables run into the next ones"
            ERR
        ENDIF

        MAC TITLE_KERNEL
        SUBROUTINE
        lda tslice
        sta $3F                 ; the next picture's copy goes on from here
        ldy #62
.row    sta WSYNC               ; ---- the even strips. ARCANON's loop, but from the cartridge and not from RAM
        ldx .zone,y             ; 4
        lda zc,x                ; 8
        sta COLUP0              ; 11
        sta.w COLUP1            ; 15
        lda TIP,y               ; 19
        sta GRP0                ; 22
        lda TIP+$80,y           ; 26
        sta GRP1                ; 29
        ldx TIP+$200,y          ; 33
        lda TIP+$100,y          ; 37
        sta GRP0                ; 40
        lda TIP+$180,y          ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda TIP+$280,y          ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        sta WSYNC               ; ---- 8 dots to the right, the odd strips
        sta HMOVE               ; 3
        lda TIP+$40,y           ; 7
        sta GRP0                ; 10
        lda TIP+$C0,y           ; 14
        sta GRP1                ; 17
        ldx TIP+$240,y          ; 21
        jsr Return              ; 33
        bit frame               ; 36
        lda TIP+$140,y          ; 40
        sta GRP0                ; 43
        lda TIP+$1C0,y          ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda TIP+$2C0,y          ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bpl .row+2              ; 76, the next line's 0
        lda #0                  ; a blank row, and then the words
        sta GRP0
        sta GRP1
        lda ink
        sta COLUP0
        sta COLUP1
        sta WSYNC
        jmp GaGive
.zone
        include "title_zone.inc"
        IF >* != >.row
            ECHO "the title's kernel is over a page"
            ERR
        ENDIF
        ALIGN 256
        ENDM

TiKernel
        TITLE_KERNEL
        include "title_pic0.inc"

        SUBROUTINE
TiInit  lda rnd                 ; the cards and the dice turn from here on
        eor #$5A
        sta rnd
        lda rnd+2
        eor #$C3
        sta rnd+2
        lda #0
        ldx #35
.z      sta line,x
        dex
        bpl .z
        sta state
        sta view
        sta loud
        lda #WORDS
        sta ink
        lda #SL_MENU
        sta tslice
        sta wslice
        ldx #0
; falls through
; TiSay: line X of the changing ones, over the option.
TiSay   stx keep
        ldx menu
        lda TiSayLo+TI_SAYS+1,x
        sta two
        sta tail
        lda TiSayHi+TI_SAYS+1,x
        sta two+1
        sta tail+1
        ldx keep
        lda TiSayLo,x
        sta one
        lda TiSayHi,x
        sta one+1
        lda #0
        sta twait
        lda #4
        sta whalf
        rts

        SUBROUTINE
TiWork  cmp #0
        bne .draw
        STIR
        jsr Sound
        jsr TiInput
        jsr TiLive
        jsr TiColours
.draw   jmp Words

; ---------------------------------------------------------------- the controls
        SUBROUTINE
TiInput lda tmode
        bne .going
        lda btnNew
        and #$81                ; fire, or RESET
        bne .fire
        lda btnNew              ; SELECT: the next choice
        and #$02
        bne .up
        lda joyNew
        and #$20                ; down: how it works
        bne .how
        lda joyNew
        and #$C0
        beq .r
        bpl .down
.up     ldx menu
        inx
        cpx #3
        bcc .set
        ldx #0
        beq .set                ; always
.down   ldx menu
        dex
        bpl .set
        ldx #2
.set    stx menu
        jsr Tick
        ldx #0                  ; what fire does; and for a game, its name
        stx tsay
        lda menu
        beq .say
        ldx #TI_SAYS
.say    jmp TiSay
.how    lda #ROOM_HOW
        sta nextroom
.r      rts
.fire   inc tmode
        rts
.going  inc tmode
        cmp #TI_RAIN
        bcs .shut
        and #3
        bne .r
        lda tmode               ; up the scale
        lsr
        eor #$1F
        tay
        lda #6
        ldx #12
        jmp Noise
.shut   dec tlight              ; and the light goes, from the top
        bpl .r
        inc tlight
        lda #ROOM_FORTUNE
        ldx menu
        beq .go
        lda #ROOM_GAME
.go     sta nextroom
        rts

; ---------------------------------------------------------------- the light, the words, the fox
        SUBROUTINE
TiLive  lda tmode
        bne .eyes
        inc ttick
        lda ttick
        lsr
        bcs .say
        lda tlight
        cmp #TI_ZONES
        bcs .say
        inc tlight
.say    inc twait
        lda twait
        cmp #TI_SAY_FRAMES
        bcc .eyes
        ldx tsay
        inx
        cpx #TI_SAYS
        bcc .s
        ldx #0
.s      stx tsay
        jsr TiSay
.eyes   lda tlook
        beq .next
        dec tlook
        bpl .tail               ; always
.next   ldx tstep
        lda TiLook,x
        sta teye
        lda TiLong,x
        sta tlook
        inx
        cpx #TI_LOOKS
        bcc .l
        ldx #0
.l      stx tstep
.tail   lda ttick               ; two seconds still, and two of flicking
        bpl .down
        and #$10
        beq .down
        lda #3
        bne .put                ; always
.down   lda #0
.put    clc
        adc teye
        adc #SL_MENU
        sta tslice
        rts

        SUBROUTINE
TiColours
        ldx #TI_ZONES-1
.z      txa
        clc
        adc tlight
        cmp #TI_ZONES
        lda #0
        bcc .put
        lda tmode
        beq .own
        cpx #TI_SCENE
        bcc .own
        lsr
        sta keep
        txa
        clc
        adc keep
        asl
        asl
        asl
        asl
        ora #$0A
        bne .put                ; always
.own    lda TiHue,x
.put    sta zc,x
        dex
        bpl .z
        rts

        include "title_say.inc"
.n      SET 0
TiSayLo REPEAT TI_SAYS+4
        .byte <[TiWords+.n*24]
.n      SET .n+1
        REPEND
.n      SET 0
TiSayHi REPEAT TI_SAYS+4
        .byte >[TiWords+.n*24]
.n      SET .n+1
        REPEND
