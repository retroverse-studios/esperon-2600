# How AI was used

ESPERON is made with the help of generative AI models. This page says what they did, what I did, and how the work is checked. It covers the work up to 2026-12-28: a brief, a page that plays the cartridge, a report page, a manual, a cartridge that tells a fortune and plays the board game, and a pack of cards, a poster, a booklet, a box and labels to print.

## What generative AI models did

- **The brief.** Looked up the history, suggested the name and how it could work on the console, and wrote [`BRIEF.md`](BRIEF.md).
- **The program.** Wrote the 6502 assembly in `src/`, on the lab kit the other machines use, and the tests in `tests/`.
- **The cards.** Drew the 36 small pictures, the dice and the five signs, in `tools/pictures.py`, and the 36 large ones, in `tools/large.py`, and wrote what each card says in the game and in a reading. What each one does comes from the old rules, and the meanings follow the usual ones.
- **The page.** Wrote the words, the HTML, the styles and the script. An image model painted the cabinets and the dust sheets, from descriptions that a language model wrote.
- **The report page.** Wrote the QR code's program and the page it opens, from HEXON's.
- **The things to print.** Wrote the booklet, and the programs that lay out the pack, the poster, the booklet, the box and the labels. The cards on them are the cartridge's. An image model painted the fox on the box and the booklet. [The art page](art/README.md) has the words it was given. A program sets all the lettering.
- **The trailer.** An image model painted its three scenes, and the art page has those words too. Its music and voice come from generative AI models, and its game footage is recorded from the cartridge.
- **The documents.** Wrote the manual, the README, the journal and this page.

## What I did

I asked what could follow NUMERON, ASTRON and ARCANON, named Lenormand cards as one of them, and asked for a brief. I agreed to the name. I asked for every one to work on the Atari 2600. I played the first version of the game, said that it dragged at the end, and asked where the fortune telling was. I played the second and asked if the reading should zoom in on the cards. I agreed to one zoom for each pair. I found the reading hard to follow, asked if there was a summary, and agreed to a page with all of it at the end. I found the names of the four places obscure and asked for an icon for each. I asked for the QR code that the other machines have. I asked for the manual, the box, the label, the poster, the book of meanings, and the Atari cards to print. I asked for a page about how it works in every Fortune Machine, the same in each, with a colour for each part, and for a colour for each part of the reading. I asked for a code there that opens the manual on a phone. I asked for white words that tell you something and yellow ones for the stick and fire, the same on all five machines. I asked for the cards to lie on black. I asked for a title screen, with its choices and its help where the other machines have them. I said when its dust sheet should come off.

I have followed the Atari 2600 scene for years and I am not an expert on this machine. The people who worked out how to program it are.

## The song

*Thirty-Six Cards and Two Dice*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the cartridge's manual and README, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

The fonts on the page are Limelight, by Eben Sorkin, and Alegreya Sans, by Juan Pablo del Peral. Johann Kaspar Hechtel of Nuremberg published the Game of Hope about 1799. The cards were later named after Marie Anne Lenormand. The brief lists where the facts came from. The rules come from his leaflet, in Steph Myriel Es-Tragon's English translation. [The manual](MANUAL.md#which-parts-are-ours) links to it and says which rules are ours. dasm, which builds the cartridge, and Stella, which plays it, were made by other people. So was [6502.ts](https://github.com/6502ts/6502.ts), by Christian Speckner and contributors, the emulator on the page. The way six sprites are drawn in a row was worked out by programmers of the 2600 long ago.

## How the work is checked

- I play each of these games in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. This one is at the start. I plan to try it on an UnoCart and a Wi-Fi cartridge too.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- `tests/test_fair.py` throws the dice 120,000 times, and counts the faces, the pairs, and each throw beside the one before.
- `tests/test_fortune.py` has fortunes told, and compares every page with the cards as they lie on the board. It reads the large cards from what the display chip is sent, and checks every dot and colour of all 36. It also deals 50,000 times and counts where each card falls.
- `tests/test_title.py` compares every frame of the title that it looks at with the six pictures of the fox, dot by dot and colour by colour. It begins each choice in each way, and leaves the machine alone for two minutes.
- `tests/test_ink.py` presses buttons at random, reads the small words off the screen, and checks the colour of each line against one rule. The same test is on all five machines.
- `tests/test_how.py` compares the page about how it works with its words, dot by dot and colour by colour, and goes there and back 18 times. It compares the code for the manual square by square, and a program that reads QR codes reads it.
- The QR code is compared square by square with one made in Python, and a separate QR reader read it from the emulator's screen.
- `tests/test_report.mjs` compares the report page with 3,000 readings dealt in Python, and tests the shelf. A program opened the page at four screen sizes, saved a reading, deleted it and brought it back, and printed it.
- `tests/test_game.py` plays in an emulator with the joystick, whole games and every card from 4 to 36, and compares each turn with the rules written a second time in Python. Every frame is 262 lines, which is what a television expects.
- `tools/booklet.py` stops if any of a card's words are missing from its page. `tools/deck.py` stops if the back of a card shows which way up it is.
- A program opened the front page at four screen sizes and looked for errors. It switched the cartridge on there and had a whole fortune told, with the page's own buttons, from the title to the QR code and back.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/esperon-2600/issues) or send a pull request.

## The project history

Commits that a model helped with carry a `Co-Authored-By` line. So far that is all of them.
