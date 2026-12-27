; The kit's table of rooms: the title and the game, and the fortune.
RoomSlice  .byte SL_MENU, SL_FORTUNE
RoomInitLo .byte <(GaInit-1), <(FoInit-1)
RoomInitHi .byte >(GaInit-1), >(FoInit-1)
RoomWorkLo .byte <(GaWork-1), <(FoWork-1)
RoomWorkHi .byte >(GaWork-1), >(FoWork-1)
RoomKernLo .byte <(GaKernel-1), <(GaKernel-1)
RoomKernHi .byte >(GaKernel-1), >(GaKernel-1)
