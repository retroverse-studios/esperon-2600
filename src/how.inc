; how.inc: how the machine works, on one page. The same in every Fortune Machine.
;
; Down on the title comes here, and fire or the stick goes back. It is a picture in the cartridge, not
; in RAM, made by tools/how.py from words/how.txt: 96 dots by 80 rows, with a colour for every row.
; The loop is the lab kit's, less its cursor, which leaves the time to change the colour.
; It needs KIT_SCANLINES, ROOM_MENU and a slice of its own, and nothing else of the cartridge's.

        SUBROUTINE
HowInit rts

        SUBROUTINE
HowWork cmp #0
        bne .r
        lda joyNew
        bne .back
        lda btnNew
        beq .r
.back   lda #ROOM_MENU
        sta nextroom
.r      rts

        SUBROUTINE
HowKernel
        ldy #79
        jmp .row

        ALIGN 256
.row    sta WSYNC               ; ---- the even strips
        lda How0,y              ; 4
        sta GRP0                ; 7
        lda How2,y              ; 11
        sta GRP1                ; 14
        ldx How8,y              ; 18
        jsr Return              ; 30
        bit frame               ; 33
        lda How4,y              ; 37
        sta GRP0                ; 40
        lda How6,y              ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda How10,y             ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        nop                     ; 67
        nop                     ; 69
        sta WSYNC               ; ---- 8 dots to the right, the odd strips
        sta HMOVE               ; 3
        lda How1,y              ; 7
        sta GRP0                ; 10
        lda How3,y              ; 14
        sta GRP1                ; 17
        ldx How9,y              ; 21
        lda HowInk,y            ; 25
        sta COLUP0              ; 28: before the sprites begin
        sta COLUP1              ; 31
        bit frame               ; 34
        nop                     ; 36
        lda How5,y              ; 40
        sta GRP0                ; 43
        lda How7,y              ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda How11,y             ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bpl .row+2              ; 76, the next line's 0
        IF >.row != >*
            ECHO "the kernel of the page about how it works crosses a page"
            ERR
        ENDIF
        jmp HiOff

        include "how_pic.inc"
