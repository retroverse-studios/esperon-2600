"""What the web page needs to give the cartridge's own readings.

    python3 tools/web_data.py                       writes site/report/data.js and site/img/cards
    python3 tools/web_data.py --cases 300           readings and what is right for them, for tests/test_report.mjs

The words and the pictures are the cartridge's, from the files it is built from. It has only
capitals; the page has small letters too.
"""
import json, os, random, re, sys

import data, large, pictures, qr

SITE = os.path.join(data.ROOT, "site")
PLACES = [("The past", "Left of you, and the corner above it"), ("On your mind", "Above you, and the corner to the right of it"),
          ("The reason why", "Below you, and the corner to the left of it"), ("What is next", "Right of you, and the corner below it")]


def small(text):
    """A capital at the start of each sentence, and for I."""
    t = re.sub(r"\bi\b", "I", text.lower())
    return re.sub(r"(^|[.?!] )([a-z])", lambda m: m[1] + m[2].upper(), t)


def name(card):
    return card[1].title()


def everything():
    cs, rs = data.cards(), data.readings()
    return {"places": [{"name": n, "lies": l} for n, l in PLACES], "names": [name(c) for c in cs], "means": [small(r[0]) for r in rs],
            "things": [small(r[1]) for r in rs], "colours": [r[2].lower() for r in rs], "tries": [small(r[3]) for r in rs]}


def cases(n):
    """Readings dealt in Python, with their links and what the page should say"""
    rng, out, cs, rs = random.Random(5), [], data.cards(), data.readings()
    for i in range(n):
        me = 28 + i % 2
        around = rng.sample([c for c in range(1, 37) if c != me], 8)
        key = [rng.randrange(10) for _ in range(3)]
        out.append({"code": qr.message(me, around, key), "key": key, "me": me, "around": around,
                    "names": [cs[c - 1][1] for c in around], "means": [rs[c - 1][0] for c in around],
                    "says": [f"{rs[a - 1][1]} {rs[b - 1][2]}" for a, b in zip(around[::2], around[1::2])], "try": rs[around[6] - 1][3]})
    return out


HUES = [0x9C, 0x6C, 0x2C, 0xCC, 0x0C]        # the cartridge's colours for past, mind, why, next and something to try


def art():
    """The large cards, 32 dots by 28 rows, and the signs. The page stretches them to a television's shape."""
    from PIL import Image
    from palette import rgb
    out = os.path.join(SITE, "img", "cards")
    os.makedirs(out, exist_ok=True)
    for n, p in enumerate(large.large(), 1):
        im = Image.new("RGB", (32, 28), rgb(0x0E))
        for y, (dots, ink) in enumerate(p):
            for x, c in enumerate(dots):
                if c == "#":
                    im.putpixel((4 + x, 1 + y), rgb(ink))
        im.quantize(16).save(os.path.join(out, f"{n}.png"), optimize=True)
    for n, s in enumerate(pictures.signs(), 1):
        im = Image.new("RGBA", (6, 8), (0, 0, 0, 0))
        for y, row in enumerate(s):
            for x, c in enumerate(row[:6]):
                if c == "#":
                    im.putpixel((x, y), (*rgb(HUES[n - 1]), 255))
        im.save(os.path.join(out, f"sign-{n}.png"), optimize=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--cases"]:
        print(json.dumps(cases(int(sys.argv[2]))))
    else:
        art()
        with open(os.path.join(SITE, "report", "data.js"), "w") as f:
            f.write("// Made by tools/web_data.py from the cartridge's own words. Do not edit.\nexport default "
                    + json.dumps(everything(), ensure_ascii=False, indent=0) + ";\n")
