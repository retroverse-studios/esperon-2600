"""Play whole games by the joystick, and compare each turn with the rules written again in Python.

    python3 tests/test_game.py [PART]    (after make) about a minute. PART is one of a, b, c, d

In the kit's cycle-exact 6507. The dice are the cartridge's own, except in the part that
puts a counter three cards before each of the 36 and throws a 1 and a 2, so that every card is landed on.
Then the kit's checks: every frame 262 lines, no stray read or write, the stack clear.
"""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools")]
from labtest import Lab, report     # noqa: E402
import data                         # noqa: E402
from font import G, uncells         # noqa: E402

ROM, SYM = (os.path.join(ROOT, "build", "esperon." + e) for e in ("bin", "sym"))
GLYPH = {tuple(rows): ch for ch, rows in G.items()}
TITLE, TURN, SHAKE, THROW, WALK, CARD, HEART, PAUSE, OVER = range(9)
CARDS = {c[0]: c for c in data.cards()}


class Rules:
    """The game again, from the two accounts of the old rules, and nothing taken from the cartridge."""
    def __init__(self, stakes=(10, 10), pot=12):
        self.pos, self.purse, self.pot, self.stuck = [1, 1], list(stakes), pot, [False, False]

    def pay(self, p, n):
        n = min(n, self.purse[p]); self.purse[p] -= n; self.pot += n

    def take(self, p, n):
        n = min(n, self.pot); self.purse[p] += n; self.pot -= n

    def throw(self, p, a, b, heart):
        """-> what happens: 'held', 'won', 'back' or the card"""
        if self.stuck[p]:
            if a != b:
                return "held"
            self.stuck[p] = False
        to, back = self.pos[p] + a + b, False
        if to > 36:
            to, back = 72 - to, True
        self.pos[p] = to
        if self.pos[1 - p] == to:
            self.stuck[1 - p] = False
        for n in {4: [2], 7: [3], 11: [2], 19: [2], 27: [2], 34: [2]}.get(to, []):
            self.pay(p, n)
        for n in {16: [6], 25: [3], 33: [2]}.get(to, []):
            self.take(p, n)
        if to in (8, 21, 36):
            self.stuck[p] = True
        if to == 35:
            if back:
                return "back"
            self.take(p, self.pot)
            return "won"
        self.pos[p] = {3: 12, 6: 2, 11: 13, 14: 5, 22: 20, 26: 20, 28: 31, 29: 32, 24: heart}.get(to, to)
        return to


class Game(Lab):
    def until(self, what, limit=900):
        for _ in range(limit):
            if what():
                return
            self.frame()
        raise AssertionError("never happened")

    def poke(self, name, i, v):
        self.m.ram[((self.sym[name] & 0x7F) + i) & 0x7F] = v

    def said(self):
        self.until(lambda: not self.z("whalf"))
        lit = self.picture()
        out = []
        for row in (67, 74):
            cell = [tuple("".join("#" if (c * 4 + i, row + r) in lit else "." for i in range(4)) for r in range(5)) for c in range(24)]
            out.append(" ".join(uncells("".join(GLYPH.get(c, "?") for c in cell)).split()))
        return tuple(out)

    def now(self):
        return [self.z("pos"), self.z("pos", 1)], [self.z("purse"), self.z("purse", 1)], self.z("pot"), [bool(self.z("stuck")), bool(self.z("stuck", 1))]

    def start(self, two):
        self.frames(20)
        assert self.said() == ("THE GAME OF HOPE", "< ONE PLAYER >"), self.said()
        if two:
            self.press("R")
            assert self.said() == ("THE GAME OF HOPE", "< TWO PLAYERS >"), self.said()
        self.press(fire=True)

    def turn(self, rules, two, rng, dice=None, moved=False):
        """One turn from beginning to end. -> the dice, and what came of them"""
        self.until(lambda: self.z("state") == TURN)
        p, robot = self.z("who"), not two and self.z("who") == 1
        held = rules.stuck[p]
        a, b = self.said()
        want = ("ESPERON NEEDS A DOUBLE" if robot else "A DOUBLE SETS YOU FREE") if held else ["YOUR TURN. HOLD FIRE", "ESPERON THROWS", "RED'S TURN. HOLD FIRE", "BLUE'S TURN. HOLD FIRE"][2 * two + p]
        assert moved or a == want, (a, want)      # moved: the test put it there after the words went up
        names = ("RED", "BLUE") if two else ("YOU", "ESPERON")
        assert b == f"{names[0]} {rules.purse[0]} {names[1]} {rules.purse[1]} POT {rules.pot}", b
        if not robot:
            self.frames(rng.randrange(12))
            for _ in range(12 + rng.randrange(8)):
                self.frame(fire=True)
        self.until(lambda: self.z("state") == THROW)
        if dice:
            self.poke("die", 0, dice[0] - 1); self.poke("die", 1, dice[1] - 1)
        self.until(lambda: self.z("state") != THROW)
        d = self.z("die") + 1, self.z("die", 1) + 1
        assert all(1 <= x <= 6 for x in d), d
        heart = rng.choice([28, 29])
        if self.z("state") == PAUSE:
            assert self.said()[0] == "NOT A DOUBLE. NOT YET", self.said()
            what = rules.throw(p, *d, 0)
        else:
            if held:
                assert self.said()[0] == "A DOUBLE! FREE TO GO", self.said()
            self.until(lambda: self.z("state") in (CARD, HEART, OVER))
            at = self.z("pos", p)
            if self.z("state") == HEART:
                assert self.said() == ("THE HEART. WHICH ONE?", "< GENTLEMAN LADY >"), self.said()
                if robot:
                    self.until(lambda: self.z("state") != HEART)
                    heart = 28 if self.z("left") == 4 else 29
                else:
                    self.press("L" if heart == 28 else "R")
            what = rules.throw(p, *d, heart)
            if what == "won":
                assert self.said()[0] == (["RED WINS THE POT!", "BLUE WINS THE POT!"] if two else ["YOU WIN THE POT!", "ESPERON WINS THE POT"])[p], self.said()
            elif what == "back":
                assert self.said() == ("THE ANCHOR, BACKWARDS.", "THAT DOES NOT COUNT."), self.said()
            else:
                assert what == at, (what, at)
                if what != 24:
                    assert self.said() == (f"{at}. {CARDS[at][1]}", CARDS[at][2]), self.said()
        while not (self.z("state") == OVER or self.z("state") == TURN and self.z("who") != p):     # fire turns the page
            self.frame(fire=self.z("state") in (CARD, PAUSE) and self.z("clock") > 15 and not self.n % 2)
        assert self.now() == (rules.pos, rules.purse, rules.pot, rules.stuck), (d, what, self.now(), vars(rules))
        return d, what


def part(name):
    out, rng = [], random.Random(name)
    g = Game(ROM, SYM)
    if name in "ab":                                # whole games, one player and two
        two = name == "b"
        g.start(two)
        rules, turns, won, seen = Rules(), 0, 0, set()
        while won < 1 or turns < 25:
            d, what = g.turn(rules, two, rng)
            turns += 1; seen.add(what)
            if what == "won":
                won += 1
                first = 1 - g.z("who")
                g.frames(60)
                p = rules.purse[:]
                if 0 in p:
                    p, rules.pot = [16, 16], 0
                stake = [min(6, x) for x in p]
                g.press(fire=True)
                rules = Rules([x - s for x, s in zip(p, stake)], sum(stake))
                assert g.z("who") == first and g.now() == (rules.pos, rules.purse, rules.pot, rules.stuck), (g.now(), vars(rules))
        out.append((True, f"{'two players' if two else 'against ESPERON'}: {won} won, {turns} turns, as the rules say"))
        g.press(reset=True)
        out.append((g.z("state") == TITLE, "RESET goes back to the title"))
    else:                                           # every card, from three before it
        g.start(name == "c")
        rules = Rules()
        cards = range(4, 37)
        for to in cards:
            p = g.z("who")
            for x, v in ((p, to - 3), (1 - p, rng.choice([to, 1]))):
                g.poke("pos", x, v); rules.pos[x] = v
                g.poke("stuck", x, 0); rules.stuck[x] = False
            if rules.pos[1 - p] == to:              # and somebody held there is let go
                g.poke("stuck", 1 - p, 1); rules.stuck[1 - p] = True
            dice = (1, 2)
            d, what = g.turn(rules, name == "c", rng, dice)
            assert what in (to, "won"), (what, to)
            if what == "won":
                g.frames(60); g.press(fire=True)
                rules = Rules(); rules.purse, rules.pot = [g.z("purse"), g.z("purse", 1)], g.z("pot")
        for at, d in ((36, (3, 4)), (33, (3, 1)), (30, (6, 6)), (36, (1, 1)), (8, (2, 2)), (8, (2, 3))):     # past the end, and held
            p = g.z("who")
            for x, v in ((p, at), (1 - p, 1)):
                g.poke("pos", x, v); rules.pos[x] = v
                g.poke("stuck", x, x == p and at in (8, 36)); rules.stuck[x] = x == p and at in (8, 36)
            g.turn(rules, name == "c", rng, d, True)
        out.append((True, f"{'two players' if name == 'c' else 'against ESPERON'}: every card from 4 to 36, past the end, and held there"))
    g.finish(out)
    return out


if __name__ == "__main__":
    names = sys.argv[1:] or list("abcd")
    with ProcessPoolExecutor(4) as pool:
        report([r for part_ in pool.map(part, names) for r in part_])
