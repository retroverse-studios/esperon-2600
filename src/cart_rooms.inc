; The kit's table of rooms: one, the game.
RoomSlice  .byte SL_MENU
RoomInitLo .byte <(GaInit-1)
RoomInitHi .byte >(GaInit-1)
RoomWorkLo .byte <(GaWork-1)
RoomWorkHi .byte >(GaWork-1)
RoomKernLo .byte <(GaKernel-1)
RoomKernHi .byte >(GaKernel-1)
