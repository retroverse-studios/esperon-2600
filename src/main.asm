; ESPERON for the Atari 2600: Lenormand cards, and the board game they came from.
; So far it is the game: 36 cards in a square, two dice and two counters.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K banks
; of RAM. The game is one room, game.inc. The board and the dice are drawn by a kernel
; of their own, board.inc, and the kit draws the two lines of words under them.
; tools/data.py packs the words and the pictures.

        processor 6502

SLICES          = 16            ; 32K. The last is the kit's fixed slice
SL_MENU         = 0             ; room 0: the game
SL_BOARD        = 1             ; the kernel, the 36 pictures and the dice
SL_SAY          = 2             ; what the screen says
SL_CARDS        = 3             ; what each card says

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

        org SL_MENU * $800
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

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
