# ESPERON for the Atari 2600: brief

Written 2026-12-26. Michael agreed to the name. Everything marked *proposed* is open. "The big one" is a web version, which would come later in a project of its own, `esperon`.

## What it is

Thirty-six cards with one plain picture each: a ship, a key, a fox, a letter. A card says little alone. You read them in pairs, and the second colours the first.

They began as a board game. Johann Kaspar Hechtel of Nuremberg published *Das Spiel der Hoffnung* about 1799: lay the cards in a square of six by six, and race along them with two dice. They were later named after Marie Anne Lenormand, a famous fortune teller in Paris. So this one can be a fortune machine **and a real game for two or more players**.

## The game, from the old rules

- Everybody pays 6 to 8 marks into a pot and starts at card 1. Two dice.
- **The Anchor, 35, wins the pot**, but only by going forwards. A throw past 36 is counted back.
- The Cross, 36, holds you until somebody else lands there or you throw a double. So do the Coffin, 8, and the Mountain, 21.
- The Ship, 3, sails to the Birds, 12. The Fox, 14, sends you back to the Tree, 5. The Clouds, 6, send you back to 2. The Paths, 22, and the Book, 26, send you back to the Garden, 20.
- The Rod, 11, costs 2 marks and moves you on to 13. The Heart, 24, moves you to 28 or 29, the gentleman and the lady.
- The Stars, 16, pay 6 marks, the Ring, 25, pays 3 and the Key, 33, pays 2. The House, Snake, Tower, Letter and Fish cost 2 or 3.

Checked on 2026-12-27 in an English translation of the leaflet. The effects are all as above. It says a woman goes from the Heart to 28 and a man to 29, the pot goes to the winner, and 6 to 8 marks each.

The booklet has a second use: lay the cards out, find your own card, and "spin a jocular tale" from those around it. It gives no meanings. They came later. That is a fine thing to say on the page.

## On the Atari, *proposed*

- Six cards across is six sprites side by side, 8 dots each. The board of 36 fits the console exactly.
- A small picture for the board and a large one for a card turned over. One plain object is much easier to draw than a tarot scene.
- **Pairs.** Each card has a thing and a colouring: "a letter" and "that is not quite honest". 36 of each make 1,260 pairs from 72 short pieces.
- Three layouts: a pair, three in a row, and all 36 with your own card in the middle of it. **The last was built first, 2026-12-27**, because it is the one in the leaflet and it uses the board: eight cards around yours, read in four pairs.
- The game: 2 to 4 players with one joystick passed round, or against the console.
- Size: a guess of 32K to 64K, not measured.

- A page that plays it in a browser. **Built,** 2026-12-28, when Michael said its dust sheet could come off.

## The big one

**Begun,** 2026-12-28, in [a project of its own](https://github.com/retroverse-studios/esperon), and live at [esperon.retroverse.studio](https://esperon.retroverse.studio/). This was the plan:

A painted pack of 36, to print and cut out, with the board game's rules on the last cards. The painting tools are ARCANON's. Play the game in the browser.

## First step

**Built, 2026-12-27.** Two counters, one player against the cartridge or two people, in 32K. Michael played the first version, got held next to the Anchor and bounced about, and asked where the divination was. So the fortune came next, and the game changed: you move by either die or both, and nobody is held for more than two throws. The same day the 36 large pictures were drawn, and the reading zooms in on each pair and ends with all of it on one page. A QR code takes it to a report page. A manual, a box, a booklet, a poster and a pack to print came the same evening. A page about how it works, and a colour for each part of the reading, came on 2026-12-28. The title screen came later that day, and with it the cartridge grew to 64K. *Open:* up to four players.

The board, two dice and two counters, with the rules above. It is a game before it is a fortune machine, and the board has to be drawn for both.

## Where the facts came from

Found by searching on 2026-12-26, mostly in secondary pages. Check again at the source before any of it goes on a public page or into the cartridge.

- The Game of Hope: [Lozzy's Lenormand](https://lozzyslenormand.com/the-game-of-hope-two-ways-to-play-the-game/), [Lenormand Reader](https://www.lenormandreader.com/blog/the-game-of-hope), [Johann Kaspar Hechtel](https://en.wikipedia.org/wiki/Johann_Kaspar_Hechtel).
- Marie Anne Lenormand, 1772 to 1843, fortune teller in Paris: [Wikipedia](https://en.wikipedia.org/wiki/Marie_Anne_Lenormand). Her name was put on the cards after she died.
- The leaflet, in English: [the translation](https://www.tarotassociation.net/lenormand/GameofHope.pdf) by Steph Myriel Es-Tragon for Tarot Professionals, 2012. It is their copyright and they ask that it is not reproduced whole. We took the rules and no wording.
- Keywords for the 36 cards: the table on Wikipedia's page about Marie Anne Lenormand, and [Mary K. Greer](https://marykgreer.com/2013/07/21/the-petit-lenormand-tradition/) on the tradition and on reading the second card as an adjective. The sheet of about 1846 that gave the first meanings was not found in a form we could read.
- **Open source versions, looked for on 2026-12-27.** There are dozens on GitHub, and nearly all have no licence, so they cannot be used. [LenormandTarot](https://github.com/cbtrix/LenormandTarot), by Clara Beatriz Barbosa, is MIT: 36 cards in Portuguese with keywords, love, work and health, and four layouts. Its keywords agree with ours nearly everywhere. We copied nothing. Its nine-card square is worth remembering for the big version.
- Read again on 2026-12-27. The two accounts agree about what every card does. They disagree on which of 28 and 29 is the gentleman, and on whether the pot matters.
