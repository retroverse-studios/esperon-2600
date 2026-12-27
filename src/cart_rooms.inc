; The kit's table of rooms: the title and the game, the fortune, and the QR code.
RoomSlice  .byte SL_MENU, SL_FORTUNE, SL_QR
RoomInitLo .byte <(GaInit-1), <(FoInit-1), <(QrInit-1)
RoomInitHi .byte >(GaInit-1), >(FoInit-1), >(QrInit-1)
RoomWorkLo .byte <(GaWork-1), <(FoWork-1), <(QrWork-1)
RoomWorkHi .byte >(GaWork-1), >(FoWork-1), >(QrWork-1)
RoomKernLo .byte <(GaKernel-1), <(GaKernel-1), <(QrKernel-1)
RoomKernHi .byte >(GaKernel-1), >(GaKernel-1), >(QrKernel-1)
