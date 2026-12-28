"""Everything the cartridge reads: the words, the pictures and what each card does.

    python3 tools/data.py OUTDIR

Counts a line's cells and stops if one is too long: 24 of them, and an M or a W takes two.
"""
import os, re, sys

import large as L
import pictures as P
import qr
from font import cells

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAY = {                                 # what the screen says between cards, two lines each
    "FORTUNE": ("ESPERON", "< YOUR FORTUNE >"),
    "ONE": ("THE GAME OF HOPE", "< ONE PLAYER >"),
    "TWO": ("THE GAME OF HOPE", "< TWO PLAYERS >"),
    "YOU": ("YOUR TURN. HOLD FIRE", ""),
    "ESP": ("ESPERON THROWS", ""),
    "RED": ("RED'S TURN. HOLD FIRE", ""),
    "BLUE": ("BLUE'S TURN. HOLD FIRE", ""),
    "HELD": ("A DOUBLE SETS YOU FREE", ""),
    "HELDESP": ("ESPERON NEEDS A DOUBLE", ""),
    "STUCK": ("NOT A DOUBLE. NOT YET", ""),
    "LAST": ("NOT A DOUBLE. NEXT TIME", ""),
    "PICK": ("THE HEART. WHICH ONE?", "< GENTLEMAN     LADY >"),
    "BACK": ("THE ANCHOR, BACKWARDS.", "THAT DOES NOT COUNT."),
    "WINYOU": ("YOU WIN THE POT!", ""),
    "WINESP": ("ESPERON WINS THE POT", ""),
    "WINRED": ("RED WINS THE POT!", ""),
    "WINBLUE": ("BLUE WINS THE POT!", ""),
    "WHO": ("WHICH CARD IS YOU?", "< GENTLEMAN     LADY >"),
    "ASK": ("THINK OF A QUESTION.", "HOLD FIRE TO SHUFFLE"),
    "MIX": ("SHUFFLING", "LET GO WHEN YOU LIKE"),
    "THERE": ("YOU ARE THE RED ONE.", "FIRE: READ ROUND YOU"),
    "SEND": ("THAT IS YOUR FORTUNE.", "< SEND TO MY PHONE >"),       # what next, in F_END's order
    "AGAIN": ("THAT IS YOUR FORTUNE.", "< READ IT AGAIN >"),
    "ANY": ("THAT IS YOUR FORTUNE.", "< LOOK AT ANY CARD >"),
    "TITLE": ("THAT IS YOUR FORTUNE.", "< START AGAIN >"),
    "HOW": ("DOWN: HOW IT WORKS", ""),      # the title's upper line, by turns
    "LOOK": ("MOVE TO ANY CARD.", "FIRE: BACK"),
}
WAYS = ("THE PAST:", "ON YOUR MIND:", "THE REASON WHY:", "WHAT IS NEXT:")       # left, above, below, right
WHERE = ("PAST", "MIND", "WHY", "NEXT")         # the same four on the page with all of it
TRY = "SOMETHING TO TRY:"
WAIT, HEART, WIN = 0x80, 0x81, 0x82


def cards():
    out = []
    for r in open(os.path.join(ROOT, "words", "cards.txt")).read().splitlines():
        if r and r[0] != "#":
            n, name, says, does = [x.strip() for x in (r + " ").split("|")]
            pay, go = 0, 0
            for d in does.split():
                if d[0] in "+-":
                    pay = int(d)
                else:
                    go = {"WAIT": WAIT, "HEART": HEART, "WIN": WIN}.get(d) or int(d[1:])
            out.append((int(n), name, says, pay, go))
    assert [c[0] for c in out] == list(range(1, 37))
    return out


def readings():
    """For each card: what it means, as a thing, as a colouring, and something to try"""
    rows = [[x.strip() for x in r.split("|")] for r in open(os.path.join(ROOT, "words", "readings.txt")).read().splitlines() if r and r[0] != "#"]
    assert [int(r[0]) for r in rows] == list(range(1, 37)) and all(len(r) == 5 for r in rows)
    return [r[1:] for r in rows]


def say(text, room=24, to=str.center):
    s = cells(text)
    assert len(s) <= room, f"{text!r} is {len(s)} cells, not {room}"
    return "        .byte " + ",".join(f"${ord(c):02X}" for c in to(s, room)) + f"   ; {text}\n"


def halves(name):
    a, b = cells(name) + " ", cells("& " + name)
    assert max(len(a), len(b)) <= 12, name
    return "        .byte " + ",".join(f"${ord(c):02X}" for c in a.rjust(12) + b.ljust(12)) + f"   ; {name}\n"


STRIDE = 27                             # a strip of a large picture: 26 rows, the bottom one first, and a blank one. Nine to a page


def big(out, head):
    """The large pictures, 18 to a slice, each four strips: three of 8 dots and one of colours. And where each strip is"""
    where = []
    for half in (0, 1):
        strips = []
        for p in L.large()[half * 18:half * 18 + 18]:
            strips += [[P.bits(r[0][k:k + 8]) for r in reversed(p)] for k in (0, 8, 16)] + [[r[1] for r in reversed(p)]]
        with open(os.path.join(out, f"big{half}.inc"), "w") as f:
            f.write(head)
            for page in range(8):
                f.write("        ALIGN 256\n" + "".join(table("", [0] + s) for s in strips[page * 9:page * 9 + 9]) + "        .byte 0\n")
    for card in range(36):
        s = card % 18 * 4
        where.append([(0xF000 + k // 9 * 256 + k % 9 * STRIDE) for k in range(s, s + 4)])
    with open(os.path.join(out, "bigptr.inc"), "w") as f:
        f.write(head + "".join(table(f"Big{'LH'[h]}{k}", [w[k] >> 8 * h for w in where]) for k in range(4) for h in (0, 1)))


def table(name, vals):
    return name + "\n" + "".join("        .byte " + ",".join(f"${v & 255:02X}" for v in vals[i:i + 12]) + "\n" for i in range(0, len(vals), 12))


def main(out):
    head = "; Made by tools/data.py. Do not edit.\n"
    cs = cards()
    with open(os.path.join(out, "say.inc"), "w") as f:
        f.write(head + "".join(f"SAY_{k} = {i}\n" for i, k in enumerate(SAY)))
        f.write(f"SAYS = {len(SAY)}\nSayWords\n" + "".join(say(t) for p in SAY.values() for t in p))
    with open(os.path.join(out, "cards.inc"), "w") as f:
        f.write(head + "CardWords\n" + "".join(say(f"{n}. {name}") + say(says) for n, name, says, _, _ in cs))
    rs = readings()
    with open(os.path.join(out, "mean.inc"), "w") as f:
        f.write(head + "".join(say(f"{c[0]}. {c[1]}") + say(r[0]) for c, r in zip(cs, rs)))
    with open(os.path.join(out, "names.inc"), "w") as f:        # half a line each: a name to end at the middle, and "& NAME" to begin there. Then the directions
        f.write(head + "".join(halves(c[1].removeprefix("THE ")) for c in cs) + "".join(map(say, WAYS)))
    big(out, head)
    qr.tables(out)
    with open(os.path.join(out, "pairs.inc"), "w") as f:
        f.write(head + "".join(say(r[1]) + say(r[2]) for r in rs))
    with open(os.path.join(out, "all.inc"), "w") as f:          # the pairs again from the left edge, for the page with all of it: a thing goes beside its label
        f.write(head + "".join(say(r[1], 16, str.ljust) + say(r[2], 24, str.ljust) for r in rs) + "AllWhere\n" + "".join(say(t, 8, str.ljust) for t in WHERE))
    with open(os.path.join(out, "signs.inc"), "w") as f:        # the bottom row first, and a blank one before them all
        f.write(head + table("Signs", [0] * 8) + "".join(table(f"; {n}", [P.bits(r) for r in reversed(s)]) for n, s in zip(P.SIGNS, P.signs())))
    with open(os.path.join(out, "advice.inc"), "w") as f:
        f.write(head + "".join(say(TRY) + say(r[3]) for r in rs))
    with open(os.path.join(out, "does.inc"), "w") as f:         # one for card 0 too, which is nowhere
        f.write(head + f"D_WAIT = ${WAIT:02X}\nD_HEART = ${HEART:02X}\nD_WIN = ${WIN:02X}\n")
        f.write(table("Pay", [0] + [c[3] for c in cs]) + table("GoTo", [0] + [c[4] for c in cs]))
    with open(os.path.join(out, "pics.inc"), "w") as f:         # 13 rows each, the bottom one first and the top one blank. Three rows of cards to a page
        f.write(head)
        pics = [[P.bits(r) for r in reversed(p)] + [0] for p in P.pictures()]
        for half in (0, 1):
            f.write(f"        ALIGN 256\nPics{half}\n" + "".join(table(f"; {P.NAMES[i]}", pics[i]) for i in range(half * 18, half * 18 + 18)))
    with open(os.path.join(out, "dice.inc"), "w") as f:         # each with four blank rows after it, and four before the first
        f.write(head + table("Blank4", [0] * 4) + "Dice\n" + "".join(table(f"; {n}", [P.bits(r) for r in reversed(P.die(n))] + [0] * 4) for n in range(1, 7)))


if __name__ == "__main__":
    main(sys.argv[1])
