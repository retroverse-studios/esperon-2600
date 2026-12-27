# ESPERON

Lenormand cards for the Atari 2600, and the dice game they came from. Thirty-six cards with one plain picture each, read in pairs. Before anybody told fortunes with them they were the squares of a board game, the Game of Hope, and that is the part you can play now.

**[Its page](https://esperon-2600.retroverse.studio/)**, where the machine is still under a dust sheet.

**Status, 2026-12-28:** the board game plays from beginning to end, against the cartridge or between two people. The fortune telling is not there yet. The [brief](BRIEF.md) says what is planned and the [journal](JOURNAL.md) tells how it goes.

## Try it

`stella -bs 3E downloads/esperon.bin`, a 32K cartridge. The arrow keys and the space bar are the joystick, and F2 is RESET (Fn+F2 on a Mac laptop).

1. Choose one player or two with left and right, and press fire. Two players pass the joystick.
2. Hold fire to shake the dice, and let go to throw.
3. The counter walks, and the card it stops on has its say. Some cost marks, some pay, some send you on or back. The Coffin, the Mountain and the Cross hold you until you throw a double or somebody else lands there.
4. At the Heart, choose the gentleman or the lady.
5. The first to the Anchor, card 35, takes the pot. You must arrive forwards: a throw past card 36 is walked back.

`make` builds it, with [dasm](https://dasm-assembler.github.io/) and Python 3. `make test` checks that the dice are fair, and plays whole games and every card by the joystick against the rules written a second time. What the cards say and do is in [`words/cards.txt`](words/cards.txt), and their pictures are in [`tools/pictures.py`](tools/pictures.py). `kit/` is the lab kit that the other machines are built on.

## The rules

They follow two modern accounts of the booklet that came with the game about 1799, on [Lozzy's Lenormand](https://lozzyslenormand.com/the-game-of-hope-two-ways-to-play-the-game/) and [Lenormand Reader](https://www.lenormandreader.com/blog/the-game-of-hope). We have not seen the booklet. Where the accounts say nothing, we chose: everybody has 16 marks and puts in 6, a double both frees you and moves you, and a card that sends you somewhere has no more to say when you get there. In the accounts the Heart sends a woman to one card and a man to the other. Here you pick.

The dice are fair, and the shuffle will be. The meanings belong to a tradition that grew up after the game. It is for fun: there is no scientific evidence that it tells anybody anything, and nothing here predicts anything.

## The family

ESPERON is one of the Fortune Machines, with [NUMERON](https://github.com/retroverse-studios/numeron-2600), [ASTRON](https://github.com/retroverse-studios/astron-2600), [ARCANON](https://github.com/retroverse-studios/arcanon-2600) and [HEXON](https://github.com/retroverse-studios/hexon-2600), which can be played now. [RUNON](https://github.com/retroverse-studios/runon-2600), [SABLON](https://github.com/retroverse-studios/sablon-2600) and [BIORON](https://github.com/retroverse-studios/bioron-2600) are planned with it.

## The page

`site/` is the page. It is written by `tools/soon.py` in [fortune-machines](https://github.com/retroverse-studios/fortune-machines), so change it there.

## Who made this, and how

ESPERON is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.

## Licence

The code and the cartridge are under the MIT licence ([`LICENSE`](LICENSE)). The words, pictures and documents are under CC BY-NC-SA 4.0 ([`LICENSE-DOCS`](LICENSE-DOCS)).
