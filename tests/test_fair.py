"""Are the dice fair? python3 tests/test_fair.py, a few seconds.

The cartridge stirs a 32-bit number once a frame, and takes three bits of it for each die in the frame
after fire is let go, and again in the next frame if they say 6 or 7. This does the same for 120,000 throws in a
row, with a different wait before each, and counts faces, pairs, and each throw beside the one before it.
"""
import random, sys


def stir(n):
    for _ in range(11):
        n = n >> 1 ^ (0x80200003 if n & 1 else 0)
    return n


def throws(k, rng):
    n = 0x00C3005A
    for _ in range(rng.randrange(9999)):
        n = stir(n)
    for _ in range(k):
        for _ in range(12 + rng.randrange(20)):     # short waits, which are the harder test
            n = stir(n)
        die = [None, None]
        while None in die:
            n = stir(n)
            for x in (0, 1):
                v = n >> 8 * x & 7
                if die[x] is None and v < 6:
                    die[x] = v
        yield die


def chi(counts, cells):
    want = sum(counts.values()) / cells
    return sum((counts.get(i, 0) - want) ** 2 / want for i in range(cells))


def main():
    K, rng = 120000, random.Random(3)
    one, two, pair, after = {}, {}, {}, {}
    last = None
    for a, b in throws(K, rng):
        one[a] = one.get(a, 0) + 1; two[b] = two.get(b, 0) + 1; pair[a * 6 + b] = pair.get(a * 6 + b, 0) + 1
        if last is not None:
            after[last * 11 + 0 + (a + b)] = after.get(last * 11 + a + b, 0) + 1
        last = a + b
    bad = 0
    for name, c, cells, limit in (("the first die", one, 6, 20.5), ("the second", two, 6, 20.5), ("the 36 pairs", pair, 36, 66.6)):
        x = chi(c, cells); ok = x < limit; bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {name}: chi-square {x:.1f}, under {limit} for fair dice 999 times in 1,000")
    ways = [min(i, 10 - i) + 1 for i in range(11)]
    x = sum((after.get(i * 11 + j, 0) - w) ** 2 / w for i in range(11) for j in range(11) for w in [(K - 1) * ways[i] * ways[j] / 1296])
    ok = x < 173.6; bad += not ok                       # 120 degrees of freedom
    print(f"  {'ok  ' if ok else 'FAIL'}  a throw and the one before it: chi-square {x:.1f}, under 173.6")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
