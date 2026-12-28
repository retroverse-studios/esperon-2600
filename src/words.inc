; words.inc: the page with all of the reading. No board: the kit's whole picture, which is words, in five bands,
; each in the colour that its pair had. It is the kit's own loop, without the cursor.
; Between two bands is a blank row, and the colour changes there.

        SUBROUTINE
AllWords lda #RAM_PIC
        sta $3E
        lda #5
        sta krow
        ldy #79                 ; it is late, so the first row, which is blank, is not drawn either
        sta WSYNC
.band   lda #0                  ; the row above may have ended in letters
        sta GRP0
        sta GRP1
        dey
        dec krow
        bmi .end
        ldx krow
        lda BandInk,x
        sta COLUP0
        sta COLUP1
        lda BandEnd,x
        sta kt
        sta WSYNC
        sta WSYNC
.row    lda COL0,y              ; 4
        sta GRP0                ; 7
        lda COL2,y              ; 11
        sta GRP1                ; 14
        ldx COL8,y              ; 18
        jsr Return              ; 30
        bit kt                  ; 33
        lda COL4,y              ; 37
        sta GRP0                ; 40
        lda COL6,y              ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda COL10,y             ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        sta WSYNC
        sta HMOVE               ; 3
        lda COL1,y              ; 7
        sta GRP0                ; 10
        lda COL3,y              ; 14
        sta GRP1                ; 17
        ldx COL9,y              ; 21
        nop                     ; 23
        nop                     ; 25
        lda #0                  ; 27
        sta HMP0                ; 30
        sta HMP1                ; 33
        bit kt                  ; 36
        lda COL5,y              ; 40
        sta GRP0                ; 43
        lda COL7,y              ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda COL11,y             ; 57
        sta GRP1                ; 60
        bit kt                  ; 63
        nop                     ; 65
        dey                     ; 67
        cpy kt                  ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bne .row                ; 76, the next line's 0
        IF >.row != >*
            ECHO "the loop of the page of words crosses a page, at", .row
            ERR
        ENDIF
        beq .band               ; always
.end    sta WSYNC
        jmp HiEnd
BandEnd .byte 0, 15, 30, 46, 62 ; from the bottom: something to try, next, why, mind and past
BandInk .byte TRY_HUE+8, NEXT_HUE+8, WHY_HUE+8, MIND_HUE+8, PAST_HUE+8
