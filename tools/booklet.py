"""The booklet: all 36 cards, what each means, and how to read them and play with them. To read or print.

    python3 tools/booklet.py            writes site/print/esperon-booklet.pdf, 28 pages of A5

The pictures come from tools/large.py and tools/pictures.py, the short words from words/readings.txt and
words/cards.txt, as they do on the cartridge, and the longer ones from words/booklet.txt. Needs Pillow, Chrome
(set CHROME to its path if it is elsewhere) and pdftotext. It fails if something does not fit on its page, or if
a card's words are not all there.
"""
import base64, html, io, os, subprocess, sys, tempfile
from collections import Counter

from PIL import Image

import data, deck
from palette import rgb
from web_data import name, small

OUT = os.path.join(data.ROOT, "site", "print", "esperon-booklet.pdf")
PAGES, FIRST = 28, 6                            # the cards begin on this page, two to each
CARDS, READ = data.cards(), data.readings()
esc = lambda t: html.escape(t).replace("'", "’")


def longer():
    rows = [[x.strip() for x in r.split("|")] for r in open(os.path.join(data.ROOT, "words", "booklet.txt")).read().splitlines() if r and r[0] != "#"]
    assert [int(r[0]) for r in rows] == list(range(1, 37)) and all(len(r) == 3 for r in rows)
    return [r[1:] for r in rows]


LONG = longer()


def the(n):
    """Its name in the middle of a sentence"""
    return name(CARDS[n - 1]).replace("The ", "the ")


def pair(a, b):
    return esc(small(f"{READ[a - 1][1]} {READ[b - 1][2]}"))


def board(n):
    """Its small picture on the board, black or red as it is there"""
    ink = rgb((0x00, 0x42)[(n - 1 + (n - 1) // 6) % 2])
    im = Image.new("RGBA", (8, 12), (0, 0, 0, 0))
    for y, r in enumerate(deck.SMALL[n - 1]):
        for x, c in enumerate(r):
            if c == "#":
                im.putpixel((x, y), (*ink, 255))
    return deck.img(im, "width:6.9mm;height:6mm")


def sign(i, wide=3.4):
    return f'<span class="sign">{deck.dots([r[:6] for r in deck.SIGNS[i]], "#2c6a1c", wide / 6, wide / 6)}</span>'


def game(n):
    """What the card says in the game, and does"""
    return esc(small(deck.does(n) + ".")) if deck.does(n) else "Nothing happens."


def with_(n):
    """Two cards to try it with: once first and once second. Different ones for every card."""
    a, b = (n + 12) % 36 + 1, (n + 22) % 36 + 1
    return f'With {the(a)}: <i>{pair(n, a)}</i> After {the(b)}: <i>{pair(b, n)}</i>'


def entry(n):
    means, thing, colour, tries = READ[n - 1]
    text, mind = LONG[n - 1]
    return f"""<article id="c{n}"><div class="pic">{deck.shown(n, 50)}</div><div>
<h2><span>{n}</span> {name(CARDS[n - 1])}</h2><p class="under">{esc(small(means))} <em>{esc(mind)}</em></p>
<p>{esc(text)}</p>
<p>{with_(n)}</p>
<p><b>Try:</b> {esc(small(tries))}</p>
<p class="game">{board(n)}<span><b>In the game:</b> {esc(game(n))}</span></p></div></article>"""


def square(me, around, high=17):
    """Nine cards as they lie. around: a pair at a time, the past first"""
    a = around
    at = [(a[1], "past"), (a[2], "mind"), (a[3], "mind"), (a[0], "past"), (me, "you"), (a[6], "next"), (a[5], "why"), (a[4], "why"), (a[7], "next")]
    return '<div class="square">' + "".join(f'<div class="{c}">{deck.shown(n, high)}<small>{name(CARDS[n - 1]).replace("The ", "")}</small></div>' for n, c in at) + "</div>"


PLACES = [("The past", "What has been. The card on your left, and the corner above it."),
          ("On your mind", "What you are thinking about. The card above you, and the corner to its right."),
          ("The reason why", "What is underneath it all. The card below you, and the corner to its left."),
          ("What is next", "Where it is going. The card on your right, and the corner below it.")]
STORY = 28, [4, 14, 5, 18, 17, 7, 12, 15]


def page(cover):
    font = lambda f: "data:font/woff2;base64," + base64.b64encode(open(os.path.join(data.ROOT, "site", "fonts", f), "rb").read()).decode()
    b = io.BytesIO()
    Image.open(cover).convert("RGB").save(b, "JPEG", quality=88)
    art = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    me, a = STORY
    lay = "".join('<div class="{}">{}</div>'.format(c, "You" if c == "you" else sign(i, 7) if i is not None else "+") for c, i in
                  (("past", None), ("mind", 1), ("mind", None), ("past", 0), ("you", None), ("next", 3), ("why", None), ("why", 2), ("next", None)))
    places = "".join(f"<li>{sign(i)}<span><b>{n}.</b> {t}</span></li>" for i, (n, t) in enumerate(PLACES))
    told = "".join(f"<li>{sign(i)}<span><b>{PLACES[i][0]}.</b> {name(CARDS[a[2 * i] - 1])} and {the(a[2 * i + 1])}: <i>{pair(a[2 * i], a[2 * i + 1])}</i></span></li>" for i in range(4))
    table = "".join(f"<tr><td>{n}</td><th>{name(CARDS[n - 1]).replace('The ', '')}</th><td>{esc(small(READ[n - 1][1]).rstrip(','))}</td><td>{esc(READ[n - 1][2].lower().replace(' i ', ' I '))}</td></tr>" for n in range(1, 37))
    mine = '<div class="mine"><p>Date <u></u> My question <u class="long"></u></p>' + "".join(f"<p>{sign(i)} <u class='long'></u> and <u></u></p>" for i in range(4)) + '<p>My story</p><p><u class="full"></u></p><p><u class="full"></u></p><p><u class="full"></u></p></div>'
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>ESPERON: the booklet</title><style>
@font-face {{ font-family: Limelight; src: url({font("limelight-latin-400-normal.woff2")}); }}
@font-face {{ font-family: Sans; src: url({font("alegreya-sans-latin-400-normal.woff2")}); }}
@font-face {{ font-family: Sans; font-weight: 700; src: url({font("alegreya-sans-latin-700-normal.woff2")}); }}
@page {{ size: 148mm 210mm; margin: 11mm 10mm 12mm; @bottom-center {{ content: counter(page); font: 9pt Sans, sans-serif; color: #2c6a1c; }} }}
@page :first {{ margin: 0; @bottom-center {{ content: none; }} }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0; font: 11pt/1.36 Sans, sans-serif; color: #14200f; }}
section {{ break-after: page; }} section:last-child {{ break-after: auto; }} svg {{ display: block; }}
h1, h2 {{ font: 400 21pt/1.1 Limelight, serif; margin: 0 0 3mm; color: #1f5412; }} h3 {{ font: 700 12.5pt/1.2 Sans, sans-serif; margin: 4.5mm 0 1mm; }}
p {{ margin: 0 0 2.2mm; }} a {{ color: inherit; }} ol {{ margin: 0 0 2mm; padding-left: 5mm; }} li {{ margin-bottom: 1.2mm; }}
i, em {{ font-style: normal; }} i {{ color: #8a1c12; }}
.cover {{ height: 210mm; background: #0c2600; color: #fbf3e4; position: relative; overflow: hidden; }}
.cover img {{ position: absolute; left: 0; bottom: 0; width: 148mm; height: 163mm; object-fit: cover; object-position: 50% 40%; }}
.cover h1 {{ font-size: 53pt; line-height: 1; color: #fbf3e4; margin: 0; padding: 10mm 10mm 0; }} .cover p {{ padding: 1mm 10.5mm 0; font-size: 14pt; color: #f4cf5c; }}
.cards {{ height: 186mm; display: grid; grid-template-rows: 1fr 1fr; gap: 5mm; }}
article {{ display: grid; grid-template-columns: 41mm 1fr; gap: 6mm; align-items: start; font-size: 11.8pt; border-top: 0.4mm solid #2c6a1c; padding-top: 4.5mm; }} .pic {{ display: grid; justify-content: center; padding-top: 1mm; }}
article h2 {{ margin-bottom: 0.8mm; }} h2 span {{ margin-right: 1.5mm; }} .under {{ font-weight: 700; margin-bottom: 1.6mm; }} .under em {{ font-weight: 400; color: #5a6a50; }}
.game {{ display: flex; gap: 2.4mm; align-items: center; margin: 0; }}
.sign {{ flex: none; display: inline-block; }} .places {{ list-style: none; padding: 0; }} .places li {{ display: flex; gap: 3mm; align-items: start; margin-bottom: 2mm; }} .places .sign {{ margin-top: 0.7mm; width: 3.6mm; }}
.lay {{ display: grid; grid-template-columns: repeat(3, 19mm); grid-auto-rows: 19mm; gap: 1.6mm; justify-content: center; margin: 3mm 0 5mm; }} .lay div {{ display: grid; place-items: center; border-radius: 1.2mm; font: 700 13pt Sans, sans-serif; }}
.past {{ background: #f6e3a6; }} .mind {{ background: #cfe3f2; }} .why {{ background: #ecd3ea; }} .next {{ background: #cfe8c4; }} .you {{ background: #a31a1a; color: #fff; }}
.square {{ display: grid; grid-template-columns: repeat(3, 24mm); gap: 1.6mm; justify-content: center; margin: 2mm 0 4mm; }} .square div {{ border-radius: 1.2mm; padding: 1.6mm 0 0.8mm; display: grid; justify-items: center; }} .square small {{ font-size: 8.6pt; }} .square .you {{ background: #fff; color: inherit; outline: 0.6mm solid #a31a1a; outline-offset: -0.6mm; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.8pt; line-height: 1.12; }} td, th {{ text-align: left; padding: 0.33mm 1.5mm 0.33mm 0; border-bottom: 0.15mm solid #c4d2ba; }} thead th {{ color: #2c6a1c; }}
.rules {{ width: 100%; font-size: 10.5pt; }} .rules td, .rules th {{ padding: 1mm 2mm 1mm 0; }}
.mine {{ border-top: 0.4mm solid #2c6a1c; padding-top: 4mm; margin-bottom: 5mm; }} .mine p {{ margin-bottom: 3.3mm; }} .mine u {{ display: inline-block; width: 27mm; border-bottom: 0.25mm solid #14200f; text-decoration: none; height: 1em; }} .mine u.long {{ width: 62mm; }} .mine u.full {{ width: 100%; }}
.about p {{ font-size: 10.4pt; }}
</style><body>
<section class="cover"><h1>ESPERON</h1><p>The booklet: 36 cards, and what they mean</p><img src="{art}" alt=""></section>
<section><h2>Read your fortune</h2>
<p>ESPERON is a pack of 36 cards for the Atari 2600. Each has one plain picture: a ship, a key, a fox, a letter. This booklet says what they mean. You can use it beside the cartridge, or with the pack that you can print.</p>
<h3>On the cartridge</h3><ol><li>Choose YOUR FORTUNE, and say which card is you: the gentleman or the lady.</li><li>Think of a question. Hold the button to shuffle, and let go when you like.</li><li>All 36 cards are laid out, and yours has a red counter. Press to turn the pages. The last page has the whole reading on it.</li><li>Then you can send it to your phone.</li></ol>
<h3>With real cards</h3><ol><li>Take out the card that is you, 28 or 29, and put it in the middle of the table.</li><li>Think of a question, and shuffle the rest.</li><li>Deal eight cards around it, face up, to make a square of nine.</li><li>Read them in four pairs. The next page says how.</li></ol>
<p>Your cards can also go in at <a href="https://esperon-2600.retroverse.studio/report.html#make">esperon-2600.retroverse.studio</a>, which writes the reading out for you.</p>
<p>A question that starts with <b>what</b> or <b>how</b> gives you more to think about than one that wants a yes or a no.</p></section>
<section><h2>Four pairs around you</h2><div class="lay">{lay}</div><ul class="places">{places}</ul>
<h3>How a pair works</h3><p>One card says little alone. In a pair, the first card is a thing, and the second one describes it. The first is always the one right beside you, and the second is its corner.</p>
<p>The Letter is a letter. With the Fox in its corner it is <i>{pair(27, 14)}</i> With the Heart there, it is <i>{pair(27, 24)}</i> Turn a pair round and it changes. The Fox with the Letter in its corner is <i>{pair(14, 27)}</i></p>
<p>That makes 1,260 pairs. Page {FIRST + 18} has the words for all of them.</p></section>
<section><h2>One whole reading</h2>{square(me, a)}<ul class="places">{told}</ul>
<p>Now join them. Here is one way: something at home was not quite straight. You are thinking about an old tie that you can trust. Things are shifting underneath, and a serious talk is on the way.</p>
<p>The card on your right also suggests something to try. Here it is the Birds, so: <i>{esc(small(READ[a[6] - 1][3]))}</i></p>
<p>The cards do not know what you asked. A house could be your home, your family or the place you work, and you decide which. Somebody else would tell the same nine cards differently.</p></section>
<section><h2>The Game of Hope</h2><p>These pictures were the squares of a board game before anybody told fortunes with them. Lay the cards out in order, six by six, or use the poster. You need two dice, and something for a counter each.</p>
<ol><li>Two or more can play. Everybody has 16 coins or beans, puts 6 in the pot, and starts on the Rider, card 1.</li><li>Throw both dice. Move by either one, or by the two together.</li><li>Do what the card says. If you pay, it goes in the pot, and if you take, it comes from there.</li><li>At the Heart, choose where to go: the Gentleman, 28, or the Lady, 29.</li><li>The first to reach the Anchor, card 35, going forwards, takes the pot. If a throw would take you past card 36, count the rest of it backwards. The Anchor does not count that way.</li></ol>
<table class="rules"><tbody>
<tr><th>Wait here</th><td>The Coffin, the Mountain, the Cross. Stay until you throw a double or somebody else lands there, and for two throws at most.</td></tr>
<tr><th>Pay</th><td>The House, the Rod, the Tower, the Letter and the Fish cost 2. The Snake costs 3.</td></tr>
<tr><th>Take</th><td>The Stars give 6, the Ring 3 and the Key 2.</td></tr>
<tr><th>Go on</th><td>The Ship to 12, the Rod to 13, the Gentleman to 31, the Lady to 32.</td></tr>
<tr><th>Go back</th><td>The Clouds to 2, the Fox to 5, the Paths and the Book to 20.</td></tr></tbody></table>
<p style="margin-top:3mm">Two rules are ours: moving by one die if you like, and getting out after two throws. In the old rules you always moved by both, and you could be stuck for a long time.</p></section>
{"".join(f'<section class="cards">{entry(n)}{entry(n + 1)}</section>' for n in range(1, 37, 2))}
<section><h2>Every pair there is</h2><p>Read the first card’s words from the middle, and then the second card’s from the right.</p><table><thead><tr><th></th><th>Card</th><th>If it is beside you</th><th>If it is the corner</th></tr></thead><tbody>{table}</tbody></table></section>
<section><h2>Your own readings</h2>{mine}{mine}</section>
<section><h2>And some more</h2>{mine}{mine}</section>
<section><h2>Where they come from</h2>
<p>About 1799 a firm in Nuremberg sold a game called <b>Das Spiel der Hoffnung</b>, the Game of Hope. Johann Kaspar Hechtel made it. He owned a brass factory, and wrote parlour games as well. You laid the 36 cards in a square and raced along them with two dice. The cards had small playing cards printed at the top too, so the same pack would do for other games.</p>
<p>The leaflet in the box had one more idea. Shuffle the cards, lay them all out, find the gentleman or the lady, and make up a merry story from the ones around them. It gave no meanings.</p>
<p>Marie Anne Lenormand (1772 to 1843) was the famous fortune teller in Paris in Napoleon’s time. After she died, publishers put her name on this pack, and by the 1840s it came with a sheet that said what each card meant. We found nothing that shows she ever used it.</p>
<p>So the fortune telling is younger than the pictures. The pack is still called a Lenormand, people all over the world still read it, and they do not all agree on the meanings. That is part of the fun.</p>
<h3>How others read it</h3><p>Many readers lay out all 36 and read the whole table, or put three or five in a row. Most agree on one thing: read the cards together, and let one describe another. Reading the nine around you in four pairs is ESPERON’s own way. It gives four short sentences, which is about as much as an Atari can say at once.</p></section>
<section class="about"><h2>About this booklet</h2>
<p>The meanings of the cards follow the usual ones. The words are ESPERON’s own, and so is reading the nine in four pairs. It is all for fun: there is no scientific evidence that it tells anybody anything, and nothing here predicts anything.</p>
<p>The rules of the game come from the leaflet that was sold with it about 1800. We read it in the English translation by Steph Myriel Es-Tragon, published by Tarot Professionals, and none of its wording is used here.</p>
<p>ESPERON is made by RetroVerse Studios with the help of generative AI models, under the direction of Michael Borck. The models wrote the program, the words and this booklet, drew the cards and painted the cover. The cards are the cartridge’s own, dot for dot. The full account is at <a href="https://esperon-2600.retroverse.studio/ai-use.html">esperon-2600.retroverse.studio/ai-use.html</a>.</p>
<p>Mistakes may remain. If you find one, please <a href="https://github.com/retroverse-studios/esperon-2600/issues">open an issue or send a pull request</a>.</p>
<p>The pack to cut out, the poster and the cartridge are at <a href="https://esperon-2600.retroverse.studio/print.html">esperon-2600.retroverse.studio/print.html</a>.</p>
<p>This booklet is under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. Atari and Atari 2600 are trademarks of their owner, which did not make or endorse this.</p></section>
</body></html>"""


def count(t):
    return Counter(html.unescape(t).split())


def pdf(text, out):
    with tempfile.TemporaryDirectory() as tmp:
        src, new = os.path.join(tmp, "b.html"), os.path.join(tmp, "b.pdf")
        open(src, "w", encoding="utf8").write(text)
        subprocess.run([deck.CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/p", "--no-pdf-header-footer", "--generate-pdf-document-outline", f"--print-to-pdf={new}", "file://" + src], check=True, capture_output=True, timeout=110)
        said = [count(p) for p in subprocess.run(["pdftotext", new, "-"], capture_output=True, text=True, check=True).stdout.split("\f")[:-1]]
        if len(said) != PAGES:
            heads = [" ".join(p.split()[:5]) for p in subprocess.run(["pdftotext", new, "-"], capture_output=True, text=True).stdout.split("\f")]
            sys.exit(f"{len(said)} pages, not {PAGES}: something does not fit. They begin: {heads}")
        for n in range(1, 37):
            want = count(esc(" ".join([str(n), name(CARDS[n - 1]), small(READ[n - 1][0]), *LONG[n - 1], small(READ[n - 1][3])])))
            if want - said[FIRST - 1 + (n - 1) // 2]:
                sys.exit(f"Not on the page of card {n}: {want - said[FIRST - 1 + (n - 1) // 2]}")
        open(out, "wb").write(open(new, "rb").read())
    print(f"{os.path.relpath(out, data.ROOT)}: {PAGES} pages, {os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    pdf(page(os.path.join(data.ROOT, "art", "box.png")), OUT)
    deck.small(OUT, 12, 600, os.path.join(os.path.dirname(OUT), "booklet-small.jpg"))
