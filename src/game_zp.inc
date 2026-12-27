; The program's variables, from the kit's ROOMZP. More sit in the kit's
; multiply pointers, which nothing uses in a cartridge with KIT_NO_MULTIPLY.
one     = pSL                   ; two bytes: the first line of words on the screen
two     = pSH                   ; and the second,
wslice  = pDL                   ; the slice they are in,
whalf   = pDL+1                 ; and how many halves of them are still to draw
keep    = pDH                   ; scratch
third   = pDH+1
; The kernel's, in the kit's text scratch, which is idle while the picture is drawn.
kt      = mw
en0     = mw+1                  ; is each counter in this row of cards? 2 if it is
en1     = mb
krow    = r0                    ; the row of cards, 0 to 5

rnd     ds 4                    ; 32 bits, never 0
state   ds 1
clock   ds 1                    ; frames since the state began, up to 255
held    ds 1                    ; bit 7 is fire now, bit 6 is fire last time
loud    ds 1                    ; the sound, dying away
two_up  ds 1                    ; 0: against ESPERON. 1: two players
who     ds 1                    ; whose turn: 0 red, 1 blue
pos     ds 2                    ; the card each counter is on, 1 to 36
stuck   ds 2                    ; 1: held there
purse   ds 2                    ; marks
pot     ds 1
left    ds 1                    ; steps still to walk
dirn    ds 1                    ; 1 forwards, $FF back
turned  ds 1                    ; 1: it has been to the end and is coming back
hop     ds 1                    ; 1: a card sent it. Not a walk, so where it stops does nothing
die     ds 2                    ; 0 to 5, or $FF not known yet
dlo     ds 2                    ; the picture of each die, for the kernel: which face, and how far up
view    ds 1                    ; 1: the dice are over the board
xs      ds 2                    ; where each counter is on the screen,
ys      ds 2                    ; and in which row
line    ds 24                   ; a line of words with numbers in it
ptr     ds 12                   ; six pictures, for the kernel
