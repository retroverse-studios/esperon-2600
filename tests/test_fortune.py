"""Have fortunes told by the joystick, and check every page against the cards that were dealt.

    python3 tests/test_fortune.py [PART]    (after make) under a minute. PART is a, b, c or d

The board is read from the picture's own order in memory. The words are read off the screen.
What each should say is worked out here from words/*.txt and a 6 by 6 square, and nothing taken from the
cartridge. Then the shuffle: a Python copy of it, first shown to deal what the cartridge deals, and then run
many times to see that every card is as likely in every place.
"""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tests"), os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools")]
import data                                     # noqa: E402
from labtest import report                      # noqa: E402
from test_game import Game, ROM, SYM, CARDS     # noqa: E402
from test_fair import stir                      # noqa: E402

READ = data.readings()
WHO, ASK, MIX, DEAL, READING, LOOK = range(6)
WAYS = [("BEHIND YOU:", (0, -1), (-1, -1)), ("ON YOUR MIND:", (-1, 0), (-1, 1)),
        ("UNDER YOUR FEET:", (1, 0), (1, -1)), ("AHEAD OF YOU:", (0, 1), (1, 1))]


def name(n):
    return f"{n}. {CARDS[n][1]}"


class Teller(Game):
    def board(self):
        """rows of card numbers, 1 to 36"""
        return [[self.z("deal", c * 6 + r) + 1 for c in range(6)] for r in range(6)]

    def rnd(self):
        return sum(self.z("rnd", i) << 8 * i for i in range(4))

    def begin(self, me, hold):
        self.frames(30)
        assert self.said() == ("ESPERON", "< YOUR FORTUNE >"), self.said()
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
        pages = [(("YOU ARE THE RED ONE.", "FIRE: READ ROUND YOU"), 0)]
        for way, (y, x), (v, u) in WAYS:
            a, k = b[r + y][c + x], b[r + v][c + u]
            pages += [((way, name(a)), (r + y) * 6 + c + x + 1), (("AND BESIDE IT:", name(k)), (r + v) * 6 + c + u + 1),
                      ((READ[a - 1][1], READ[k - 1][2]), (r + v) * 6 + c + u + 1)]
        pages.append((("SOMETHING TO TRY:", READ[b[r][c + 1] - 1][3]), r * 6 + c + 2))
        for i, (words, blue) in enumerate(pages):
            assert self.said() == words, (i, self.said(), words)
            assert self.z("pos", 1) == blue, (i, blue)
            if i == 5:                              # back a page, and on again
                self.press("L"); self.frames(9)
                assert self.said() == pages[4][0], self.said()
                self.press("R"); self.frames(9)
            self.press(**({"fire": True} if i % 2 else {"stick": "R"})); self.frames(9)
        assert self.z("state") == LOOK and self.said() == ("THAT IS YOUR FORTUNE.", "NOW LOOK AT ANY CARD"), self.said()
        return b, r, c

    def look(self, b, r, c, rng, steps):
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
    for turn, (me, hold) in enumerate({"a": [(28, 45), (29, 20)], "b": [(29, 77), (28, 33)], "c": [(29, 51), (29, 90)]}[p]):
        g.begin(me, hold)
        b, r, c = g.reading(me)
        g.look(b, r, c, rng, 25)
        out.append((True, f"the {'lady' if me == 29 else 'gentleman'}: 14 pages, back and on, and 25 looks round, all as dealt"))
        g.frames(20)
        g.press(**({"reset": True} if turn else {"fire": True}))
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
        report([r for part_ in pool.map(part, sys.argv[1:] or list("abcd")) for r in part_])
