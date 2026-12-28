; words.inc: the page with all of the reading. No board: the kit's whole picture, which is words, in five bands,
; each in the colour that its pair had. It is the kit's own loop, without the cursor.
; Between two bands is a blank row, and the colour changes there.
; TwoLines is the lowest two bands of it, under the board: a colour for each line of words, from ink and upink.

        SUBROUTINE
TwoLines ldx #1
        ldy #14                 ; row 15 is blank
        bne .go                 ; always
AllWords ldx #5
        ldy #78                 ; it is late, so the first row, which is blank, is not drawn either
.go     stx krow
        lda #RAM_PIC
        sta $3E
        sta WSYNC
.band   ldx krow
        lda ink
        cpx #1
        bcc .own
        lda upink
        cpx #2
        bcc .own
        lda BandInk-2,x
.own    sta COLUP0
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
        lda #0                  ; the row above may have ended in letters
        sta GRP0
        sta GRP1
        dey
        dec krow
        bmi .end
        jmp .band               ; too far for a branch
.end    sta WSYNC
        jmp HiEnd
; BandEnd and BandInk are at the end of zoom.inc, whose loops must each stay within a page.
