"""The title: the fox, the words, the three choices, and the ways in and out.

    python3 tests/test_title.py     (after make) about a minute

Every frame of it that is looked at is one of the six pictures of tools/title.py, dot by dot and colour by colour, from
what the display chip is sent and when. All six are seen, and all the words. Fire and RESET begin what was chosen.
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_game import Game, ROM, SYM, report, TURN      # noqa: E402
import title                                            # noqa: E402

GRP0, GRP1, COLUP0, COLUP1 = 0x1B, 0x1C, 0x06, 0x07
PICS = [["".join(map(str, r)) for r in title.picture(n)] for n in range(6)]


class Title(Game):
    def lit(self):
        self.until(lambda: self.z("room") == 0 and not self.z("clearing") and self.z("tlight") == len(title.HUE), 200)

    def shown(self):
        """-> the 63 rows of dots, and each row's colour, of one frame"""
        lines, write, m = {}, self.m.write, self.m

        def spy(addr, v):
            if not addr & 0x1080:
                lines.setdefault(m.clk // 76, []).append((m.clk % 76, addr & 0x3F, v))
            write(addr, v)
        m.write = spy
        self.frame()
        del m.write
        rows = [w for _, w in sorted(lines.items())]
        rows = [([(c, r, v) for c, r, v in w if r in (GRP0, GRP1)], [(c, v) for c, r, v in w if r in (COLUP0, COLUP1)]) for w in rows]
        rows = [w for w in rows if len(w[0]) == 6][:126]
        assert len(rows) == 126, len(rows)
        assert {tuple((c, r) for c, r, _ in g) for g, _ in rows[::2]} == {((22, GRP0), (29, GRP1), (40, GRP0), (47, GRP1), (50, GRP0), (57, GRP1))}
        assert {tuple((c, r) for c, r, _ in g) for g, _ in rows[1::2]} == {((10, GRP0), (17, GRP1), (43, GRP0), (50, GRP1), (53, GRP0), (60, GRP1))}
        dots, ink = [], []
        for (a, tint), (b, none) in zip(rows[::2], rows[1::2]):
            assert [c for c, _ in tint] == [11, 15] and tint[0][1] == tint[1][1] and not none
            dots.append("".join(f"{x:08b}{y:08b}" for (_, _, x), (_, _, y) in zip(a, b)))
            ink.append(tint[0][1])
        return dots, ink


def waits(_):
    """It waits: the pictures, their colours and the words, for as long as it takes to say everything twice."""
    g, out, seen, says = Title(ROM, SYM), [], set(), []
    g.lit()
    hue = [title.HUE[y // 3] for y in range(63)]
    while g.n < 2300:
        dots, ink = g.shown()
        n = g.z("tslice") - g.sym["SL_MENU"]
        assert dots == PICS[n] and ink == hue, (g.n, n)
        seen.add(n)
        if not g.z("whalf"):
            a, b = g.said()
            assert b == title.OPTIONS[0], b
            if a not in says[-1:]:
                says.append(a)
    out.append((seen == set(range(6)), f"six pictures of the fox, each as it is drawn, in its own colours: {sorted(seen)}"))
    k = len(title.SAY)
    out.append((says[:2 * k] == title.SAY * 2, f"and the words take turns: {says[:k]}"))
    g.finish(out)
    return out


def ways(k):
    """Every choice, by the stick both ways and by SELECT, and in by fire and by RESET."""
    g, out = Title(ROM, SYM), []
    for _ in range(2):
        g.lit()
        at = g.z("menu")
        for way in ("RRRR", "LLLL", "SSSS")[k] + "R" * ((k - at) % 3):
            g.press(**({"select": True} if way == "S" else {"stick": way}))
            at = (at + (-1 if way == "L" else 1)) % 3
            assert g.z("menu") == at and g.said() == (title.GAME if at else title.SAY[0], title.OPTIONS[at]), (at, g.said())
        while at != k:
            g.press("R"); at = (at + 1) % 3
        dark = set()
        g.press(**({"fire": True} if _ else {"reset": True}))
        for f in range(200):
            if g.z("nextroom") != 0xFF or g.z("room"):
                break
            if f % 5 == 0:
                dots, ink = g.shown()
                assert dots in PICS
                dark.add(sum(not i for i in ink) // 3)
            else:
                g.frame()
        assert min(dark) == 0 and max(dark) > 15 and len(dark) > 3, dark
        if k:
            g.until(lambda: g.z("room") == 4 and not g.z("clearing") and g.z("state") == TURN)
            assert g.z("two_up") == k - 1 and g.said()[0] == ("YOUR TURN. HOLD FIRE", "RED'S TURN. HOLD FIRE")[k - 1], g.said()
        else:
            g.until(lambda: g.z("room") == 1 and not g.z("clearing"))
            assert g.said()[0] == "WHICH CARD IS YOU?"
        g.frames(20)
        g.press(reset=True)
        g.until(lambda: g.z("room") == 0)
    g.lit()
    out.append((g.z("menu") == k, f"{title.OPTIONS[k]}: chosen {('to the right', 'to the left', 'by SELECT')[k]}, begun by RESET and by fire, and RESET comes back to it"))
    g.finish(out)
    return out


def alone(part):
    """Left alone before the shuffle, the title comes back after two minutes. A reading and a game wait."""
    g, out = Title(ROM, SYM), []
    g.lit()
    if part == 2:
        g.press("R")
    g.press(fire=True)
    g.until(lambda: g.z("room") == (4 if part == 2 else 1) and not g.z("clearing"))
    g.frames(5)
    if part < 2:
        g.press("R")                                    # the lady, and then think
    if part == 1:                                       # shuffled: a reading is on the table
        for _ in range(20):
            g.frame(fire=True)
        g.until(lambda: g.z("state") == 4)
    n = g.n
    while g.z("room") and g.n < n + 8200:
        g.frame()
    took = (g.n - n) / 60
    out.append((115 < took < 125 if not part else g.z("room") != 0, ("before the shuffle, the title is back after two minutes", "a reading waits", "and so does a game")[part] + f" ({took:.0f} seconds)"))
    g.finish(out)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        jobs = [pool.submit(waits, 0)] + [pool.submit(ways, k) for k in range(3)] + [pool.submit(alone, k) for k in range(3)]
        report([r for j in jobs for r in j.result()])
