; The program's variables, from the kit's ROOMZP. More sit in the kit's
; multiply pointers, which nothing uses in a cartridge with KIT_NO_MULTIPLY.
one     = pSL                   ; two bytes: the first line of words on the screen
two     = pSH                   ; and the second,
wslice  = pDL                   ; the slice they are in,
whalf   = pDL+1                 ; and how many halves of them are still to draw
keep    = pDH                   ; scratch
third   = pDH+1
from    = loud+1
which   = from+1
; The kernel's, in the kit's text scratch, which is idle while the picture is drawn.
; Two bytes of the kit's that nothing here uses: there is no cursor, and no multiplying.
ink     = cur                   ; the colour of the lower line of words,
upink   = mb                    ; and of the upper one
kt      = mw
en0     = ys                    ; bit 1: is each counter in this row of cards? The next bit is the next row's
en1     = ys+1
krow    = r0                    ; the row of cards, 0 to 5

rnd     ds 4                    ; 32 bits, never 0
state   ds 1
clock   ds 1                    ; frames since the state began, up to 255
held    ds 1                    ; bit 7 is fire now, bit 6 is fire last time
loud    ds 1                    ; the sound, dying away
        ds 2                    ; from: the card the counter left. which: the choice of dice
two_up  ds 1                    ; 0: against ESPERON. 1: two players
who     ds 1                    ; whose turn: 0 red, 1 blue
pos     ds 2                    ; the card each counter is on, 1 to 36
stuck   ds 2                    ; held there: how many more throws it may miss
purse   ds 2                    ; marks
pot     ds 1
left    ds 1                    ; steps still to walk
dirn    ds 1                    ; 1 forwards, $FF back
turned  ds 1                    ; 1: it has been to the end and is coming back
hop     ds 1                    ; 1: a card sent it. Not a walk, so where it stops does nothing
die     ds 2                    ; 0 to 5, or $FF not known yet
dlo     ds 2                    ; the picture of each die, for the kernel: which face, and how far up
view    ds 1                    ; 1: the dice are over the board. $80: the board is shuffled. $C0: two large cards. $20: words, all the way up
xs      ds 2                    ; where each counter is on the screen,
ys      ds 2                    ; and in which row: 2 for the top one, 4, 8 and so on
menu    ds 1                    ; the title's choice: a fortune, one player, two
ptr     ds 12                   ; six pictures, for the kernel
tail    ds 2                    ; the right half of the second line, if it is from somewhere else
pair    ds 1                    ; NUSIZ for the blue counter: $20 marks one card, $21 the next one too, and $60 the one below
line    ds 24                   ; a line of words with numbers in it
        ds 12
        ds 1                    ; always 0: after the last row the board's kernel looks up the card past the end of deal,
                                ; and a number over 35 there would cost it a cycle
; The fortune's, over the game's.
big     = ptr+8                 ; 2: the two large cards. The board's kernel, which needs ptr, is not drawn with them
deal    = line                  ; 36: the cards as they lie, 0 to 35, down the columns and not along the rows
page    = left                  ; of the reading
me      = dirn                  ; the card that is you, 27 or 28
home    = turned                ; and where it lies, as deal counts
sign    = pot                   ; the sign to draw beside the words, when they are up
todo    = stuck                 ; pieces of the page of words still to draw
hue     = stuck+1               ; the colour of the counter that marks a pair
choice  = who                   ; what next
idle    = two_up                ; how long nothing has been touched
at      = hop                   ; the card being looked at
next    = die                   ; the shuffle: cards still to do
; The QR code's. The first two are what its Peek reads and from which slice, and the rest is scratch.
sptr    = pSL
dslice  = pSH
rows    = pSH+1
bi      = pDL
bj      = pDL+1
bk      = pDH
low     = pDH+1
qec     = ptr                   ; 26: the correction bytes; before that, the reading's digits
qstep   = qec+26                ; what to do next
qi      = qstep+1               ; how far it has got
qready  = qi+1                  ; 1: there is a code to show
qk      = qready+1              ; the byte of the message
qb      = qk+1                  ; and its bits, as they go
qmask   = qb+1                  ; the dots of a byte to turn over
qv      = qmask+1               ; 11: the bytes that change
        IF qv+11 > deal+36
            ECHO "the QR code has more variables than the board, tail and pair"
            ERR
        ENDIF
