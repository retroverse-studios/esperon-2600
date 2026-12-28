"""Have fortunes told by the joystick, and check every page against the cards that were dealt.

    python3 tests/test_fortune.py [PART]    (after make) under a minute. PART is a, b, c, d or e

The board is read from the picture's own order in memory. The words are read off the screen.
What each should say is worked out here from words/*.txt and a 6 by 6 square, and nothing taken from the
cartridge. The large cards are read from what the display chip is sent, dot by dot, and each of the 36 is tried in
both places. Then the shuffle: a Python copy of it, first shown to deal what the cartridge deals, and then run
many times to see that every card is as likely in every place.
"""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tests"), os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools")]
import data                                     # noqa: E402
import large, pictures, qr                      # noqa: E402
from ink import DOES, TELLS                     # noqa: E402
from labtest import report                      # noqa: E402
from test_game import Game, ROM, SYM, CARDS     # noqa: E402
from test_fair import stir                      # noqa: E402

READ = data.readings()
WHO, ASK, MIX, DEAL, READING, LOOK, END = range(7)
LAST = ["SEND TO MY PHONE", "READ IT AGAIN", "LOOK AT ANY CARD", "START AGAIN"]
WAYS = [("THE PAST:", (0, -1), (-1, -1)), ("ON YOUR MIND:", (-1, 0), (-1, 1)),
        ("THE REASON WHY:", (1, 0), (1, -1)), ("WHAT IS NEXT:", (0, 1), (1, 1))]


BIG = [[(*(pictures.bits(dots[k:k + 8]) for k in (0, 8, 16)), ink) for dots, ink in p] for p in large.large()]
GRP0, GRP1, COLUP0, COLUP1, NUSIZ1, ENAM1 = 0x1B, 0x1C, 0x06, 0x07, 0x05, 0x1E
HUES = [0x94, 0x64, 0x24, 0xC4, 0x04]           # past, mind, why, next and something to try: the counter. The words are 8 brighter


def name(n):
    return f"{n}. {CARDS[n][1]}"


def short(n):
    return CARDS[n][1].removeprefix("THE ")


class Teller(Game):
    def board(self):
        """rows of card numbers, 1 to 36"""
        return [[self.z("deal", c * 6 + r) + 1 for c in range(6)] for r in range(6)]

    def sent(self):
        """what one frame sends the display chip: {line: [(cycle, register, value)]}"""
        out, write, m = {}, self.m.write, self.m
        def spy(addr, v):
            if not addr & 0x1080:
                out.setdefault(m.clk // 76, []).append((m.clk % 76, addr & 0x3F, v))
            write(addr, v)
        m.write = spy
        self.frame()
        del m.write
        return out

    def large(self):
        """The two large cards on the screen, numbers 1 to 36, or None if it is the board."""
        rows, when = [], []
        for _, w in sorted(self.sent().items()):
            g = [(c, r, v) for c, r, v in w if r in (GRP0, GRP1, COLUP0)]
            if [r for _, r, _ in g] == [GRP0, GRP1, COLUP0, GRP0]:
                rows.append((g[0][2], g[1][2], g[3][2], g[2][2])); when.append(tuple(c for c, _, _ in g))
        if len(rows) != 112:
            return None
        assert len(set(when[:56])) == len(set(when[56:])) == 1 and when[56][3] - when[0][3] == 16, when    # in step with the beam
        found = []
        for card in (rows[:56], rows[56:]):
            assert card[0::2] == card[1::2] and card[0][:3] == card[-1][:3] == (0, 0, 0)
            found.append(BIG.index(card[2:-2:2]) + 1)
        return tuple(found)

    def signs(self, tops, n):
        """The signs at the left edge, by their numbers, 1 to 5. 0 is none."""
        lit = self.picture()
        rows = [["".join("#" if (x, t + y) in lit else "." for x in range(n)) for y in range(8)] for t in tops]
        return [0 if not any("#" in r for r in s) else 1 + [[r[:n] for r in p] for p in pictures.signs()].index(s) for s in rows]

    def colours(self):
        """The colour of the blue counter, if there is one on, and of each line of words from the top"""
        counter, now, words = None, None, []
        for _, line in sorted(self.sent().items()):
            for _, r, v in line:
                if r == COLUP1:
                    now = v
            if any(r == ENAM1 and v & 2 for _, r, v in line):
                counter = now                       # its colour comes later on the same line, and before the first card
            if sum(r in (GRP0, GRP1) for _, r, _ in line) == 6 and not any(r == 0x08 for _, r, _ in line):
                words.append(now)                   # no playfield colour on it: not the board, nor a large card
        return counter, [v for i, v in enumerate(words) if not i or v != words[i - 1]]

    def marked(self):
        """Which cards the blue counter marks, 1 to 36."""
        c, two, rows = (self.z("xs", 1) - 40) // 16, 0, []
        w = [(r, v) for _, line in sorted(self.sent().items()) for _, r, v in line if r in (NUSIZ1, ENAM1)]
        for i, (r, v) in enumerate(w):              # under each row of cards: how many copies, and then on or off
            if r == NUSIZ1 and v & 0x20:
                two = v & 1
                rows.append(next(v for r, v in w[i + 1:] if r == ENAM1) >> 1 & 1)
        assert len(rows) == 6, rows
        return {r * 6 + c + k + 1 for r in range(6) if rows[r] for k in range(1 + two)}

    def rnd(self):
        return sum(self.z("rnd", i) << 8 * i for i in range(4))

    def begin(self, me, hold):
        self.frames(30)
        self.titled(0)
        self.press(fire=True)
        self.until(lambda: self.z("room") == 1 and not self.z("clearing"))
        self.frames(3)
        assert self.board() == [[r * 6 + c + 1 for c in range(6)] for r in range(6)]
        assert self.said() == ("WHICH CARD IS YOU?", "< GENTLEMAN LADY >"), self.said()
        self.press("L" if me == 28 else "R")
        assert self.z("pos") == me and self.said() == ("THINK OF A QUESTION.", "HOLD FIRE TO SHUFFLE"), self.said()
        for _ in range(hold):
            self.frame(fire=True)
        self.until(lambda: self.z("state") == READING)
        self.frames(12)

    def reading(self, me):
        b = self.board()
        assert sorted(sum(b, [])) == list(range(1, 37)), b
        (r, c), = [(r, c) for r in range(6) for c in range(6) if b[r][c] == me]
        assert 1 <= r <= 4 and 1 <= c <= 4, (r, c)
        assert self.z("pos") == r * 6 + c + 1
        pages = [(("YOU ARE THE RED ONE.", "FIRE: READ ROUND YOU"), set(), None)]
        for way, (y, x), (v, u) in WAYS:
            a, k = b[r + y][c + x], b[r + v][c + u]
            pages += [((way, f"{short(a)} & {short(k)}"), {(r + y) * 6 + c + x + 1, (r + v) * 6 + c + u + 1}, None),
                      ((READ[a - 1][1], READ[k - 1][2]), None, (a, k))]
        pages.append((("SOMETHING TO TRY:", READ[b[r][c + 1] - 1][3]), {r * 6 + c + 2}, None))
        pages.append((pages[-1][0], None, None))    # and all of it on one page, over the same advice
        whole = tuple(" ".join(t.split()) for i, w in enumerate(("PAST", "MIND", "WHY", "NEXT")) for t in (f"{w} {pages[2 + i * 2][0][0]}", pages[2 + i * 2][0][1]))
        for i, (words, blue, cards) in enumerate(pages):
            assert self.said(signs=2 if i else 0) == words, (i, self.said(signs=2), words)
            self.frame()                            # the sign comes after the words
            if 0 < i < 11:                          # an hourglass, a thought, ?, an arrow and !
                assert self.signs([65], 6) == [min((i + 1) // 2, 5)], (i, self.signs([65], 6))
            assert self.large() == cards, (i, cards)
            self.frames(3)
            assert blue is None or self.marked() == blue, (i, blue, self.marked())
            hue = HUES[(i - 1) // 2] if 0 < i < 11 else None
            if i < 10:
                assert self.colours() == (hue if blue else None, [hue + 8] if hue is not None else [TELLS, DOES]), (i, self.colours())
            if i == 10:
                assert self.z("todo")               # still being written: back, and on again
                self.press("L"); self.frames(12)
                assert self.large() is None and self.marked() == pages[9][1] and not self.z("todo")
                self.press("R")
                self.until(lambda: not self.z("todo"), 40)
                self.frames(2)
                assert self.said([r + d for r in (4, 20, 36, 52) for d in (0, 7)], 2) == whole, (self.said([r + d for r in (4, 20, 36, 52) for d in (0, 7)]), whole)
                assert self.signs([2, 18, 34, 50, 65], 6) == [1, 2, 3, 4, 5]
                assert self.said(signs=2) == words and self.z("view") == 0x20
                assert self.colours() == (None, [h + 8 for h in HUES]), self.colours()
            if i in (3, 4):                         # back a page, and on again
                self.press("L"); self.frames(9)
                assert self.said(signs=2) == pages[i - 1][0] and self.large() == pages[i - 1][2], self.said()
                self.press("R"); self.frames(9)
            self.press(**({"fire": True} if i % 2 else {"stick": "R"})); self.frames(9)
        self.at_end(0)
        self.home = b, r, c, whole
        return b, r, c

    def at_end(self, k):
        assert self.z("state") == END and self.said() == ("THAT IS YOUR FORTUNE.", f"< {LAST[k]} >"), self.said()
        assert self.large() is None and self.marked() == set()

    def choose(self, k):
        """Move to choice k at the end, the short way or the long one, and press fire."""
        while self.z("choice") != k:
            was = self.z("choice")
            way = "R" if k > was else "L"
            self.press(way); self.frames(9)
            self.at_end((was + (way == "R") - (way == "L")) % 4)
        self.press(fire=True)

    def phone(self):
        """The QR code, square by square against tools/qr.py, and back with the same cards."""
        b, r, c, whole = self.home
        self.choose(0)
        self.until(lambda: self.z("room") == 2 and not self.z("clearing") and self.z("qready") and self.z("qstep") == self.sym["QS_DONE"], 200)
        self.frames(3)
        n = qr.SIZES[qr.VERSION][0]
        shown, bits = bytes(self.m.e3ram[self.sym["RAM_QR"]][:6 * n]), ""
        for spots in qr.path(qr.VERSION):           # the bits, off the picture
            for y, x in spots:
                k, bit = qr.strip(qr.VERSION, x)
                bits += str(int(bool(shown[k * n + n - 1 - y] & bit) ^ ((y + x) % 2 == 0)))
        key = [int(ch) for ch in f"{int(bits[len(qr.FIXED) + 14:][:10], 2):03d}"]
        near = [b[r + y][c + x] for _, p, q in WAYS for y, x in (p, q)]
        text = qr.message(b[r][c], near, key)
        assert qr.reading(text) == (b[r][c], near)
        assert shown == bytes(qr.picture(qr.VERSION, qr.esperon(text))), text
        self.press(fire=True)
        self.until(lambda: self.z("room") == 1 and not self.z("clearing"))
        self.frames(8)
        self.at_end(0)
        assert self.board() == b
        self.choose(1)                              # and all of it again, after the picture was cleared
        self.until(lambda: not self.z("todo") and not self.z("whalf"), 60)
        self.frames(12)
        assert self.z("view") == 0x20 and self.said([r + d for r in (4, 20, 36, 52) for d in (0, 7)], 2) == whole
        assert self.signs([2, 18, 34, 50, 65], 6) == [1, 2, 3, 4, 5]
        self.press("R"); self.frames(9)
        self.at_end(0)
        return text

    def look(self, b, r, c, rng, steps):
        self.choose(2)
        assert self.said() == ("MOVE TO ANY CARD.", "FIRE: BACK"), self.said()
        for _ in range(steps):
            k = rng.choice("UDLR")
            y, x = r + (k == "D") - (k == "U"), c + (k == "R") - (k == "L")
            self.press(k)
            if 0 <= y < 6 and 0 <= x < 6:
                r, c = y, x
                assert self.said() == (name(b[r][c]), READ[b[r][c] - 1][0]), (self.said(), b[r][c])
            assert self.z("pos", 1) == r * 6 + c + 1


def model(n, order, me):
    """The last shuffle, from the random number at its start. -> the cards, and where each frame's three goes were"""
    nxt = 35
    while nxt:
        n = stir(n)                                 # once a frame, and then once a go
        for _ in range(3):
            if nxt:
                n = stir(n)
                mask = (1 << nxt.bit_length()) - 1
                v = n & 255 & mask
                if v <= nxt:
                    order[nxt], order[v] = order[v], order[nxt]
                    nxt -= 1
    n = stir(stir(n))                           # the next frame's, and one more
    home = (n & 3) + (7, 13, 19, 25)[n >> 2 & 3]
    at = order.index(me - 1)
    order[at], order[home] = order[home], order[at]
    return order, home, n


def part(p):
    rng, out = random.Random(p), []
    if p == "d":                                    # is the shuffle fair?
        K = 50000
        n, where, homes = 0x1C3005A, [[0] * 36 for _ in range(36)], [0] * 36
        for _ in range(K):
            for _ in range(rng.randrange(40)):
                n = stir(n)
            order, home, n = model(n, [i % 6 * 6 + i // 6 for i in range(36)], 29)
            homes[home] += 1
            for i, card in enumerate(order):
                where[i][card] += 1
        x = sum((h - K / 16) ** 2 / (K / 16) for h in homes if h)
        out.append((sum(h > 0 for h in homes) == 16 and x < 37.7, f"{K:,} deals: your card in each of 16 places, chi-square {x:.1f}, under 37.7"))
        x = tot = 0
        for i in range(36):                         # any other card: as often as any other, in this place
            seen = [w for c, w in enumerate(where[i]) if c != 28]
            want = sum(seen) / 35
            x += sum((w - want) ** 2 / want for w in seen); tot += 34
        limit = tot + 3.1 * (2 * tot) ** .5 + 7
        out.append((x < limit, f"every other card in every place: chi-square {x:.0f}, under {limit:.0f} for {tot} degrees of freedom"))
        return out
    g = Teller(ROM, SYM)
    if p == "e":                                    # every large card, in both places
        g.begin(28, 30)
        for _ in range(2):
            g.press("R"); g.frames(9)
        for a in range(36):
            k = (a * 5 + 7) % 36
            g.poke("big", 0, a); g.poke("big", 1, k)
            assert g.large() == (a + 1, k + 1), (a, k)
        out.append((True, "all 36 large cards, upper left and lower right: every dot and every colour, in step with the beam"))
        g.finish(out)
        return out
    for turn, (me, hold) in enumerate({"a": [(28, 45), (29, 20)], "b": [(29, 77), (28, 33)], "c": [(29, 51), (29, 90)]}[p]):
        g.begin(me, hold)
        b, r, c = g.reading(me)
        g.phone()
        g.look(b, r, c, rng, 25)
        out.append((True, f"the {'lady' if me == 29 else 'gentleman'}: 11 pages, four of them large and one with all of it, back and on, the QR code and back, and 25 looks round, all as dealt"))
        g.frames(20)
        if not turn:                                # fire, and then the last choice
            g.press(fire=True); g.frames(9)
            g.at_end(2)
        if turn:
            g.press(reset=True)
        else:
            g.choose(3)
        g.until(lambda: g.z("room") == 0 and not g.z("clearing"))
    g.begin(29, 5)                                  # and the Python copy deals the same
    g.press(reset=True)
    g.until(lambda: g.z("room") == 0 and not g.z("clearing"))
    g.frames(30); g.press(fire=True)
    g.until(lambda: g.z("room") == 1 and not g.z("clearing")); g.frames(5); g.press("R")
    for _ in range(37 + rng.randrange(20)):
        g.frame(fire=True)
    g.until(lambda: g.z("state") == DEAL)
    order, n = [g.z("deal", i) for i in range(36)], g.rnd()
    g.until(lambda: g.z("state") == READING)
    want, home, _ = model(n, order, 29)
    out.append(([g.z("deal", i) for i in range(36)] == want and g.z("home") == home, "the Python copy of the shuffle deals the same cards"))
    g.finish(out)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        report([r for part_ in pool.map(part, sys.argv[1:] or list("abcde")) for r in part_])
