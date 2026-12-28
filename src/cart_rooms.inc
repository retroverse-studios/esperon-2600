; The kit's table of rooms: the title, the fortune, the QR code, how it works, and the game.
RoomSlice  .byte SL_MENU, SL_FORTUNE, SL_QR, SL_HOW, SL_GAME
RoomInitLo .byte <(TiInit-1), <(FoInit-1), <(QrInit-1), <(HowInit-1), <(GaInit-1)
RoomInitHi .byte >(TiInit-1), >(FoInit-1), >(QrInit-1), >(HowInit-1), >(GaInit-1)
RoomWorkLo .byte <(TiWork-1), <(FoWork-1), <(QrWork-1), <(HowWork-1), <(GaWork-1)
RoomWorkHi .byte >(TiWork-1), >(FoWork-1), >(QrWork-1), >(HowWork-1), >(GaWork-1)
RoomKernLo .byte <(TiKernel-1), <(GaKernel-1), <(QrKernel-1), <(HowKernel-1), <(GaKernel-1)
RoomKernHi .byte >(TiKernel-1), >(GaKernel-1), >(QrKernel-1), >(HowKernel-1), >(GaKernel-1)
