# ESPERON

Lenormand cards for the Atari 2600, and the dice game they came from. Thirty-six cards with one plain picture each. Shuffle them all, find your own card, and read the eight around it. Before anybody told fortunes with them they were the squares of a board game, the Game of Hope, and you can play that too.

**[Play it in your browser](https://esperon-2600.retroverse.studio/)**. [Its manual](https://esperon-2600.retroverse.studio/manual.html), [its report page](https://esperon-2600.retroverse.studio/report.html) and [the things to print](https://esperon-2600.retroverse.studio/print.html) are open.

**Status, 2026-12-28:** it tells a fortune and sends it to a phone, and the board game plays from beginning to end, against the cartridge or between two people. There are a [manual](MANUAL.md), a box and labels, a booklet of what the cards mean, a poster, and a pack to cut out. There is a title screen, with the fox from the box. Its page plays it in a browser. The [brief](BRIEF.md) says what is planned and the [journal](JOURNAL.md) tells how it goes.

## Try it

`stella -bs 3E downloads/esperon.bin`, a 64K cartridge. The arrow keys and the space bar are the joystick, and F2 is RESET (Fn+F2 on a Mac laptop).

Left and right on the title choose a fortune, a game for one or a game for two. Fire begins. Down shows how it works, on one page, and down again draws a QR code that opens the manual on a phone.

### Your fortune

1. Say which card is you: left for the gentleman, right for the lady.
2. Think of a question, and hold fire to shuffle. Let go when you like.
3. All 36 cards are laid out, and a red counter marks yours. Fire or right turns the page, and left goes back.
4. The card on your left is the past. The one above is what is on your mind, the one below is the reason why, and the one on your right is what is next. Each place has a sign and a colour of its own. Each card is read with the corner beside it, and the corner gives it its colouring: the Tower and the Rider are "An office, on its way to you."
5. Each pair has two pages. The first marks the two cards on the board, in the pair's colour, and names them. The second shows them large and in colour, the first upper left and its companion lower right, with their sentence below.
6. The card ahead of you suggests something to try.
7. The last page has all four sentences and the advice together, to read from top to bottom.
8. Then choose with left and right: send it to a phone, read it again, look at any of the 36 cards, or start again.

**Send to my phone** draws a QR code. It opens [the report page](https://esperon-2600.retroverse.studio/report.html), which shows the nine cards as they lay, the four sentences, what each card means and how to make a story of them. You can write down your question there, save the reading, print it, delete it, or keep an archive. No server gets it: the cards are in the part of the link after the #, and a browser keeps that part to itself. They are scrambled, so nobody reads them at a glance, but whoever has the link can open it. The code is drawn only when you ask for it.

To make sense of it, join the four into one story about your question:

| Sign, label and colour | Where the cards lie | What it is about | One reading |
| --- | --- | --- | --- |
| hourglass, PAST, blue | left | what has been | The House and the Fox: "Your own house, and not quite honest." |
| thought bubble, MIND, violet | above | what you are thinking about | The Tree and the Dog: "A deep root, and you can trust it." |
| ?, WHY, gold | below | what is underneath it all | The Stork and the Snake: "A change, with a twist in it." |
| arrow, NEXT, green | right | what is coming | The Birds and the Bear: "A conversation, with real weight." |

The cards do not know your question. They give you four hints, and you decide what each has to do with it. Here is one way to tell this reading. Something at home was not quite straight. You are thinking about an old tie that you can trust. Things are shifting underneath, and a serious talk is on the way. The advice was "Ring them up." Somebody else would tell it differently, and that is the game.

### The Game of Hope

1. Two players pass the joystick.
2. Hold fire to shake the dice, and let go to throw.
3. Move by the left die, the right die or both. Left and right show where each would put you, and fire goes there. The card has its say: some cost marks, some pay, some send you on or back. The Coffin, the Mountain and the Cross hold you until you throw a double or somebody else lands there, and for two throws at most.
4. At the Heart, choose the gentleman or the lady.
5. The first to the Anchor, card 35, takes the pot. You must arrive forwards: a throw past card 36 is walked back.

`make` builds it, with [dasm](https://dasm-assembler.github.io/) and Python 3. `make test` checks that the dice and the shuffle are fair, has fortunes told and compares every page with the cards as they lie, checks every dot and colour of the 36 large cards, checks the QR code square by square, reads the page about how it works dot by dot, and plays whole games and every card by the joystick against the rules written a second time. What the cards say and do in the game is in [`words/cards.txt`](words/cards.txt), what they say in a reading is in [`words/readings.txt`](words/readings.txt), how it works is in [`words/how.txt`](words/how.txt), their small pictures are in [`tools/pictures.py`](tools/pictures.py), and the large ones are in [`tools/large.py`](tools/large.py). `kit/` is the lab kit that the other machines are built on.

## The rules

What each card does comes from the leaflet that was sold with the game about 1800. We read it in [the English translation](https://www.tarotassociation.net/lenormand/GameofHope.pdf) by Steph Myriel Es-Tragon, published by Tarot Professionals, and none of its wording is used here.

Two rules are ours, to make it quicker and to give you something to decide. In the leaflet you always move by both dice, and you are held until a double or another player frees you, however long that takes. Our test games took 26 turns that way and take about 10 to 20 now. We also chose what the leaflet does not settle: everybody has 16 marks and puts in 6, and a double both frees you and moves you. The leaflet sends a woman from the Heart to one card and a man to the other. Here you pick.

The leaflet also describes the fortune telling: shuffle, lay out all 36, find the gentleman or the lady, and make up a merry story from the cards nearby. It lays them out in four rows of eight and one of four, and gives no meanings. We use the square of the board. Which card colours which, and the rule that yours always falls in the middle so that it has eight around it, are ours. The dice and the shuffle are fair. The meanings follow the usual ones, which grew up after the game, and the words are our own. It is for fun: there is no scientific evidence that it tells anybody anything, and nothing here predicts anything.

## The family

ESPERON is one of the Fortune Machines, with [NUMERON](https://github.com/retroverse-studios/numeron-2600), [ASTRON](https://github.com/retroverse-studios/astron-2600), [ARCANON](https://github.com/retroverse-studios/arcanon-2600) and [HEXON](https://github.com/retroverse-studios/hexon-2600), which can be played now. [RUNON](https://github.com/retroverse-studios/runon-2600), [SABLON](https://github.com/retroverse-studios/sablon-2600) and [BIORON](https://github.com/retroverse-studios/bioron-2600) are planned with it. There is a bigger ESPERON for the web at [esperon.retroverse.studio](https://esperon.retroverse.studio/), and [its code](https://github.com/retroverse-studios/esperon) is open too.

## The page

`site/index.html` is the front page, with its style in `site/style.css` and `site/docs.css`. `site/play.js` runs the cartridge there, in the emulator in `site/player/`. The report page is `site/report.html` and `site/report/`, and the page of things to print is `site/print.html`. `make site` writes the report's words and pictures from the cartridge's own and tests it, makes the things to print, and turns the manual and the other documents into pages. `tools/deck.py` makes the pack and the poster, `tools/booklet.py` the booklet, with its longer words from [`words/booklet.txt`](words/booklet.txt), and `tools/compose_print.py` the box and labels, from the [painting](art/README.md).

## Who made this, and how

ESPERON is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.

## Licence

The code and the cartridge are under the MIT licence ([`LICENSE`](LICENSE)). The words, pictures, documents and things to print are under CC BY-NC-SA 4.0 ([`LICENSE-DOCS`](LICENSE-DOCS)).
