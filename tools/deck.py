#!/usr/bin/env python3
"""The cards to print and cut out, and a poster of them that is also the board of the game.

    python3 tools/deck.py OUT_DIR

Writes, in OUT_DIR:
  esperon-deck-a4.pdf, esperon-deck-letter.pdf    five sheets of eight fronts, each followed by its backs
  esperon-poster-a3.pdf                           all 36 in a square, with what each does in the game. It is A3, and prints well at A2
  deck-small.jpg, poster-small.jpg                small ones for the web page

A card is 70 by 100 mm, as ARCANON's are: a little under A7, so A7 sleeves fit it, and eight go on an A4
sheet with a margin a home printer can manage. On US Letter they are 66 by 94 mm. The backs are in the same
places as the fronts whichever way the paper is turned over, and look the same upside down. Thirty-six leaves
room for four more, and those say how to read them and how to play.

The pictures are the cartridge's large ones, from tools/large.py. The names are in its own lettering, and the
line under a name is what the card does in the game, from words/cards.txt. Chrome makes the PDFs, so every dot
stays sharp at any size. Needs Pillow, Chrome and pdftoppm.
"""
import base64, io, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

import data, large, pictures, qr
from font import G, cells
from palette import rgb

ROOT = data.ROOT
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SITE = "esperon-2600.retroverse.studio"
CLOTH, LEAF, GOLD, PAPER, INK, RED = "#143c00", "#5f9a4c", "#f4cf5c", "#fbf3e4", "#1c1c1c", "#a31a1a"
SHEETS = {"a4": (297, 210, 70, 100), "letter": (279.4, 215.9, 66, 94.3)}      # across, down, and a card
DOT = (55 / 32, 2)                                              # the shape of a large picture's dot on a television
DIE = [".#####.", "#.###.#", "#######", "###.###", "#######", "#.###.#", ".#####."]
CARDS, LARGE, SMALL, SIGNS = data.cards(), large.large(), pictures.pictures(), pictures.signs()


def picture(n):
    """Card n's large picture, 24 by 26 dots, on nothing"""
    im = Image.new("RGBA", (24, 26), (0, 0, 0, 0))
    for y, (row, ink) in enumerate(LARGE[n - 1]):
        for x, c in enumerate(row):
            if c == "#":
                im.putpixel((x, y), (*rgb(ink), 255))
    return im


def img(im, css=""):
    b = io.BytesIO()
    im.save(b, "PNG")
    return f'<img alt="" src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}" style="display:block;image-rendering:pixelated;{css}">'


def shown(n, high):
    return img(picture(n), f"width:{high * 24 * DOT[0] / (26 * DOT[1]):.2f}mm;height:{high:.2f}mm")


def runs(r):
    x = 0
    while x < len(r):
        n = 0
        while x + n < len(r) and r[x + n] == "#":
            n += 1
        if n:
            yield x, n
        x += n + 1


def dots(rows, colour, dot, high=None):
    """Rows of # and . as an SVG, each dot `dot` mm wide."""
    high = high or dot * 8 / 7
    w, h = len(rows[0]), len(rows)
    path = "".join(f"M{x} {y}h{n}v1h-{n}z" for y, r in enumerate(rows) for x, n in runs(r))
    return (f'<svg width="{w * dot:.3f}mm" height="{h * high:.3f}mm" viewBox="0 0 {w} {h}" preserveAspectRatio="none" '
            f'shape-rendering="crispEdges"><path fill="{colour}" d="{path}"/></svg>')


def line(text):
    """A line in the cartridge's lettering, 5 rows, with nothing blank at its ends."""
    rows = ["".join(G[c][y] for c in cells(text)) for y in range(5)]
    left = min(r.index("#") for r in rows if "#" in r)
    right = max(r.rindex("#") for r in rows if "#" in r)
    return [r[left:right + 1] for r in rows]


def does(n):
    """What a card does in the game, in a few words, or nothing"""
    _, _, _, pay, go = CARDS[n - 1]
    out = [f"PAY {-pay}"] if pay < 0 else [f"TAKE {pay}"] if pay else []
    if go:
        out.append({data.WAIT: "WAIT HERE", data.HEART: "GO TO 28 OR 29", data.WIN: "THE POT IS YOURS"}.get(go) or (f"ON TO {go}" if go > n else f"BACK TO {go}"))
    return ". ".join(out)


def under(n, big, ink, soft):
    """A card's name, and a die with what it does in the game"""
    text = does(n)
    die = dots(DIE, soft, big * .62, big * .62) if text else ""
    return dots(line(f"{n} {CARDS[n - 1][1]}"), ink, big) + f'<div class="does" style="height:{big * 6}mm">{die}{dots(line(text), soft, big * .72) if text else ""}</div>'


def chrome(html, out):
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "page.html")
        with open(page, "w") as f:
            f.write('<!doctype html><meta charset="utf-8">' + html)
        for go in (1, 2, 3):                                # a busy computer can make it give up
            try:
                return subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={d}/profile",
                                       f"--print-to-pdf={out}", "file://" + page], check=True, capture_output=True, timeout=60)
            except subprocess.SubprocessError:
                if go == 3:
                    raise


# ------------------------------------------------------------------ the pack
def said(k, title, parts, foot=""):
    """An extra card: (heading, lines) and so on"""
    h = dots(line(title), "#2c6a1c", .74 * k)
    for head, lines in parts:
        h += "<p>" + (dots(line(head), RED, .52 * k) if head else "") + "".join(dots(line(t), INK, .5 * k) for t in lines) + "</p>"
    return f'<div class="say">{h}{foot}</div>'


def extras(k):
    read = said(k, "YOUR FORTUNE", [
        ("ASK", ["THINK OF A QUESTION.", "WHICH CARD IS YOU,", "28 OR 29?"]),
        ("LAY", ["PUT IT IN THE MIDDLE.", "SHUFFLE THE REST. DEAL", "EIGHT AROUND IT."]),
        ("READ", ["FOUR PAIRS. ONE CARD IS", "A THING, THE CORNER", "BESIDE IT SAYS MORE."]),
        ("TELL", ["JOIN ALL FOUR INTO", "ONE STORY OF YOURS."])])
    cell = lambda s, a: f'<div class="{a}">{s}</div>'
    sign = lambda i: dots([r[:6] for r in SIGNS[i]], "#2c6a1c", 1.35 * k, 1.35 * k)
    first = {3: 0, 1: 1, 7: 2, 5: 3}                        # the place that has the sign: its corner has a plus, and the same colour
    grid = "".join(cell(dots(line("YOU"), "#fff", .55 * k) if a == "you" else sign(first[j]) if j in first else dots(line("+"), "#2c6a1c", .9 * k), a)
                   for j, a in enumerate("past mind mind past you next why why next".split()))
    key = "".join(f'<div>{dots([r[:6] for r in SIGNS[i]], "#2c6a1c", .62 * k, .62 * k)}{dots(line(t), INK, .5 * k)}</div>' for i, t in enumerate(("THE PAST", "ON YOUR MIND", "THE REASON WHY", "WHAT IS NEXT")))
    where = said(k, "WHERE THEY LIE", [], f'<div class="grid">{grid}</div><div class="key">{key}</div>')
    game = said(k, "THE GAME OF HOPE", [
        ("START", ["TWO OR MORE, TWO DICE.", "LAY OUT 1 TO 36 IN ORDER.", "16 COINS EACH. PUT 6", "IN THE POT."]),
        ("MOVE", ["BY ONE DIE, OR BOTH.", "DO WHAT THE CARD SAYS."]),
        ("WAIT", ["TILL YOU THROW A DOUBLE", "OR SOMEBODY LANDS THERE.", "TWO THROWS AT MOST."]),
        ("WIN", ["REACH 35 GOING FORWARDS.", "PAST 36, COUNT BACK."])])
    code = qr.code(qr.VERSION, qr.alnum(qr.SITE) + qr.octets("#pack"))
    q = dots(["".join("#" if v else "." for v in r) for r in code], "#0c2600", 1.5 * k, 1.5 * k)
    phone = said(k, "ESPERON", [("WHAT DID THEY SAY?", [])], f'<div style="margin:{5 * k}mm 0">{q}</div>' + "".join(
        f'<div style="margin-bottom:{1.1 * k}mm">{dots(line(t), INK, .5 * k)}</div>' for t in ("POINT A PHONE HERE", "AND GIVE IT YOUR CARDS.", "FOR FUN.", "IT PREDICTS NOTHING.")))
    return [read, where, game, phone]


def back():
    """A lattice of leaves with an anchor each way up. It is the same upside down."""
    w, h = 33, 43
    im = Image.new("RGB", (w, h), CLOTH)
    a = SMALL[34]
    for y in range(h):
        for x in range(w):
            edge = min(x, w - 1 - x, y, h - 1 - y)
            if edge == 0 or edge > 1 and ((x + y) % 8 == 5 or (x - y) % 8 == 7):
                im.putpixel((x, y), tuple(int(LEAF[i:i + 2], 16) for i in (1, 3, 5)))
    im.paste(CLOTH, (9, 5, 24, 38))
    for y in range(12):
        for x in range(8):
            if a[y][x] == "#":
                im.putpixel((13 + x, 7 + y), (0xf4, 0xcf, 0x5c)); im.putpixel((w - 14 - x, h - 8 - y), (0xf4, 0xcf, 0x5c))
    assert im.tobytes() == im.rotate(180).tobytes(), "the back shows which way up a card is"
    return im


def pack(size):
    pw, ph, cw, ch = SHEETS[size]
    k = cw / 70                                             # everything on a card, to its size
    mx, my = (pw - 4 * cw) / 2, (ph - 2 * ch) / 2
    fronts = [f"{shown(n, 67 * k)}{under(n, .62 * k, INK, '#6b6b6b')}" for n in range(1, 37)] + extras(k)
    behind = f'<div class="back">{img(back(), f"width:{60 * k}mm;height:{90 * k}mm")}</div>'

    def sheet(inside):
        h = "<section>"
        for n, c in enumerate(inside):
            h += f'<div class="card" style="left:{mx + n % 4 * cw}mm;top:{my + n // 4 * ch}mm">{c}</div>'
        for x in range(5):                                  # where to cut: in the margins only
            for y0 in (0, ph - my + .6):
                h += f'<i style="left:{mx + x * cw - .05}mm;top:{y0}mm;width:.1mm;height:{my - .6}mm"></i>'
        for y in range(3):
            for x0 in (0, pw - mx + .6):
                h += f'<i style="left:{x0}mm;top:{my + y * ch - .05}mm;height:.1mm;width:{mx - .6}mm"></i>'
        return h + "</section>"
    css = f"""<style>@page {{ size:{pw}mm {ph}mm; margin:0; }} body {{ margin:0; }} svg {{ display:block; }}
section {{ position:relative; width:{pw}mm; height:{ph}mm; overflow:hidden; break-after:page; }} section:last-child {{ break-after:auto; }}
.card {{ position:absolute; box-sizing:border-box; width:{cw}mm; height:{ch}mm; padding-top:{7 * k}mm; display:flex; flex-direction:column; align-items:center; gap:{4.6 * k}mm; overflow:hidden; }}
.does {{ display:flex; align-items:center; gap:{1.6 * k}mm; margin-top:{-1.6 * k}mm; }}
.back {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; -webkit-print-color-adjust:exact; }}
.say {{ display:flex; flex-direction:column; align-items:center; }} .say p {{ margin:{3.4 * k}mm 0 0; display:flex; flex-direction:column; align-items:center; gap:{1.25 * k}mm; }}
.grid {{ display:grid; grid-template-columns:repeat(3,{15 * k}mm); grid-auto-rows:{15 * k}mm; gap:{1.6 * k}mm; margin:{4.5 * k}mm 0 {4 * k}mm; }} .grid div {{ display:grid; place-items:center; border-radius:1mm; -webkit-print-color-adjust:exact; }}
.past {{ background:#f6e3a6; }} .mind {{ background:#cfe3f2; }} .why {{ background:#ecd3ea; }} .next {{ background:#cfe8c4; }} .you {{ background:{RED}; }}
.key {{ display:grid; gap:{1.7 * k}mm; }} .key div {{ display:flex; align-items:center; gap:{2.2 * k}mm; }}
i {{ position:absolute; background:#000; }}</style>"""
    return css + "".join(sheet(fronts[n:n + 8]) + sheet([behind] * 8) for n in range(0, len(fronts), 8))


# ------------------------------------------------------------------ the poster, and the board
def poster():
    h = "".join(f'<div class="c">{shown(n, 39)}{under(n, .46, INK, "#6b6b6b")}</div>' for n in range(1, 37))
    foot = "".join(dots(line(t), c, d) for t, c, d in (("36 CARDS, AS AN ATARI 2600 DRAWS THEM. ADD TWO DICE, AND IT IS THE GAME OF HOPE", PAPER, .62), (SITE.upper(), LEAF, .6)))
    return f"""<style>@page {{ size:297mm 420mm; margin:0; }} body {{ margin:0; }} svg {{ display:block; }}
main {{ width:297mm; height:420mm; background:{CLOTH}; display:flex; flex-direction:column; align-items:center; justify-content:space-between; box-sizing:border-box; padding:11mm 0 9mm; overflow:hidden; -webkit-print-color-adjust:exact; }}
.b {{ display:grid; grid-template-columns:repeat(6,44mm); gap:2.6mm; }} .c {{ background:#fff; border-radius:1.4mm; height:57mm; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:2.6mm; }}
.does {{ display:flex; align-items:center; gap:1.2mm; margin-top:-.8mm; }}
footer {{ display:flex; flex-direction:column; align-items:center; gap:2.6mm; }}</style>
<main>{dots(line("ESPERON"), GOLD, 3)}<div class="b">{h}</div><footer>{foot}</footer></main>"""


def small(pdf, page, wide, out):
    base = os.path.splitext(out)[0]
    subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-singlefile", "-scale-to-x", str(wide * 2), "-scale-to-y", "-1", "-png", pdf, base + "-big"], check=True)
    im = Image.open(base + "-big.png").convert("RGB")
    im.resize((wide, round(im.height * wide / im.width)), Image.LANCZOS).save(out, quality=85)
    os.remove(base + "-big.png")


def main(out):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    todo = [(pack(size), f"esperon-deck-{size}.pdf") for size in SHEETS] + [(poster(), "esperon-poster-a3.pdf")]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda t: chrome(t[0], os.path.join(out, t[1])), todo))
    for name, pages in (("deck-a4", 10), ("deck-letter", 10), ("poster-a3", 1)):
        got = subprocess.run(["pdfinfo", os.path.join(out, f"esperon-{name}.pdf")], capture_output=True, text=True, check=True).stdout
        assert int(got.split("Pages:")[1].split()[0]) == pages, got
    small(os.path.join(out, "esperon-deck-a4.pdf"), 1, 900, os.path.join(out, "deck-small.jpg"))
    small(os.path.join(out, "esperon-poster-a3.pdf"), 1, 700, os.path.join(out, "poster-small.jpg"))
    print(f"the pack and the poster in {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
