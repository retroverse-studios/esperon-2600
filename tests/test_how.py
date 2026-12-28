"""Down on the title, and the page that says how the machine works. The same in every Fortune Machine.

    python3 tests/test_how.py       (after make) a few seconds

What the display chip is sent is compared with tools/how.py, dot by dot and colour by colour, on every line of the page.
Fire and the stick go back. The page is entered and left many times, at different moments, and every frame is 262 lines.
"""
import glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools")]
from labtest import Lab, report     # noqa: E402
import how                          # noqa: E402

SYM, = (p for p in glob.glob(os.path.join(ROOT, "build", "*.sym")) if not os.path.basename(p).startswith("."))
GRP0, GRP1, COLUP0, COLUP1 = 0x1B, 0x1C, 0x06, 0x07


class How(Lab):
    def sent(self):
        """what one frame sends the display chip: [[(cycle, register, value)] for each line]"""
        out, write, m = {}, self.m.write, self.m

        def spy(addr, v):
            if not addr & 0x1080:
                out.setdefault(m.clk // 76, []).append((m.clk % 76, addr & 0x3F, v))
            write(addr, v)
        m.write = spy
        self.frame()
        del m.write
        return [w for _, w in sorted(out.items())]

    def to(self, room):
        for _ in range(40):
            if self.z("room") == room and not self.z("clearing") and self.z("nextroom") & 0x80:
                return
            self.frame()
        raise AssertionError(f"not in room {room}, but {self.z('room')}")


def main():
    g, out = How(SYM[:-3] + "bin", SYM), []
    menu, page = g.sym["ROOM_MENU"], g.sym["ROOM_HOW"]
    dots, ink = how.page(os.path.join(ROOT, "words", "how.txt"))
    strips = [[int(r[s:s + 8].replace(".", "0").replace("#", "1"), 2) for s in range(0, 96, 8)] for r in dots]
    backs = [{"fire": True}] + [{"stick": s} for s in "UDLR"] + [{"reset": True}]
    g.frames(40)
    for i in range(18):
        g.press("D")
        g.to(page)
        g.frames(1 + i % 5)
        lines = [([v for _, r, v in w if r in (GRP0, GRP1)], [(c, v) for c, r, v in w if r in (COLUP0, COLUP1)], [c for c, r, _ in w if r in (GRP0, GRP1)]) for w in g.sent()]
        lines = [x for x in lines if len(x[0]) == 6]
        assert len(lines) == 160, len(lines)
        assert len({tuple(x[2]) for x in lines[::2]}) == len({tuple(x[2]) for x in lines[1::2]}) == 1    # in step with the beam
        for y in range(80):
            even, odd = lines[y * 2], lines[y * 2 + 1]
            assert even[0] == strips[y][0::2] and odd[0] == strips[y][1::2], (y, even[0], odd[0])
            assert [v for _, v in odd[1]] == [ink[y]] * 2 and max(c for c, _ in odd[1]) < 36 and not even[1], (y, odd[1])
            if "#" in dots[y]:
                assert ink[y] == ink[y - 1]         # the colour comes halfway down a row
        assert g.z("room") == page
        g.press(**backs[i % len(backs)])
        g.to(menu)
        g.frames(3 + i * 7)
        assert g.z("room") == menu
    out.append((True, "18 times to the page and back, by fire, the stick and RESET: every dot and colour of it, in step with the beam"))
    g.finish(out)
    report(out)


if __name__ == "__main__":
    main()
