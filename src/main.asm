; ESPERON for the Atari 2600: Lenormand cards, and the board game they came from.
; A reading of the eight cards around your own, and the game: two dice and two counters.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K banks
; of RAM. The title is a room, title.inc, the game is another, game.inc, and the
; reading a third, fortune.inc. The board and the dice are drawn by a kernel
; of their own, board.inc, the two large cards by another, zoom.inc, and the kit draws the two lines of words under them.
; The QR code for a phone is a room too, qr.inc, and so is how it all works, how.inc.
; tools/data.py packs the words and the pictures.

        processor 6502

SLICES          = 32            ; 64K, with 10 empty. The last is the kit's fixed slice
SL_GAME         = 0             ; room 4: the game
SL_BOARD        = 1             ; the kernel, the 36 pictures and the dice
SL_SAY          = 2             ; what the screen says
SL_CARDS        = 3             ; what each card says in the game
SL_MEAN         = 4             ; what it means in a reading
SL_PAIRS        = 5             ; and as a thing, and as a colouring
SL_ADVICE       = 6             ; and something to try
SL_FORTUNE      = 7             ; room 1: the reading
SL_NAMES        = 8             ; two names on one line, and the four directions
SL_BIG          = 9             ; the 36 large pictures, 18 here and 18 in slice 10
SL_ALL          = 11            ; the pairs again, for the page with all of the reading
SL_QR           = 12            ; room 2: the QR code,
SL_QRPATH       = 13            ; and where its squares are
SL_HOW          = 14            ; room 3: how it works
SL_MENU         = 15            ; room 0: the title, and its other pictures in slices 16 to 20
RAM_QR          = 1             ; the RAM bank it is shown from
ROOM_FORTUNE    = 1
ROOM_QR         = 2
ROOM_HOW        = 3
ROOM_GAME       = 4
HOW_BACK        = 0             ; and where it goes back to

KIT_SCANLINES   = 1             ; a picture that does not flicker
KIT_NO_MULTIPLY = 1
KIT_NO_MULSA    = 1
KIT_NO_CELLS    = 1
KIT_NO_DOTS     = 1
KIT_NO_HELP     = 1
KIT_KEEP_SELECT = 1

        include "kit_defs.inc"

        org ROOMZP
        include "game_zp.inc"
ZPEND
        IF ZPEND > $F4
            ECHO "the variables leave under 12 bytes for the stack"
            ERR
        ENDIF

        seg code

        include "stir.inc"
        org SL_GAME * $800
        rorg $F000
        include "game.inc"
        ECHO "slice 0, the game:", [$F800 - *]d, "bytes free"

        org SL_BOARD * $800
        rorg $F000
        include "board.inc"
        ECHO "slice 1, the board:", [$F800 - *]d, "bytes free"

        org SL_SAY * $800
        rorg $F000
        include "say.inc"

        org SL_CARDS * $800
        rorg $F000
        include "cards.inc"

        org SL_MEAN * $800
        rorg $F000
        include "mean.inc"

        org SL_PAIRS * $800
        rorg $F000
        include "pairs.inc"

        org SL_ADVICE * $800
        rorg $F000
        include "advice.inc"

        org SL_FORTUNE * $800
        rorg $F000
        include "fortune.inc"
        ECHO "slice 7, the fortune:", [$F800 - *]d, "bytes free"

        org SL_NAMES * $800
        rorg $F000
        include "names.inc"

        org SL_BIG * $800
        rorg $F000
        include "big0.inc"

        org [SL_BIG+1] * $800
        rorg $F000
        include "big1.inc"

        org SL_ALL * $800
        rorg $F000
        include "all.inc"

        include "qr.inc"
        IF * > $F800
            ECHO "the QR code's slice is too long"
            ERR
        ENDIF

        org SL_QRPATH * $800
        rorg $F000
        include "qr_path.inc"

        org SL_HOW * $800
        rorg $F000
        include "how.inc"
        ECHO "slice 14, how it works:", [$F800 - *]d, "bytes free"

        org SL_MENU * $800
        rorg $F000
        include "title.inc"
        ECHO "slice 15, the title:", [$F800 - *]d, "bytes free"
        MAC TITLE_PIC
        org [SL_MENU+{1}] * $800
        rorg $F000
        TITLE_KERNEL
        ENDM
        TITLE_PIC 1
        include "title_pic1.inc"
        TITLE_PIC 2
        include "title_pic2.inc"
        TITLE_PIC 3
        include "title_pic3.inc"
        TITLE_PIC 4
        include "title_pic4.inc"
        TITLE_PIC 5
        include "title_pic5.inc"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
