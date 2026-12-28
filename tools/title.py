"""The title screen: the fox from the box, on the harbour wall at night, with a letter that is already open.

    python3 tools/title.py OUTDIR               the pictures, their colours and the words, for src/title.inc
    python3 tools/title.py OUT.png [SCALE]      a look at every picture, in its colours

96 dots by 63 rows, and then the kit's two lines of words. Every three rows have a colour, HUE.
The drawing is smooth shapes, eight times too big and then made smaller, with the fine points put in dot by dot.
"""
import os, sys

from PIL import Image, ImageDraw

W, H, ASPECT, BIG = 96, 63, 1.17, 8             # a dot is narrower than a row is high
FX = 54                                         # the middle of the fox


def draw(eyes="open", tail=0, twinkle=0):
    im = Image.new("L", (W * BIG, H * BIG), 0)
    d = ImageDraw.Draw(im)

    def poly(pts, on=1, about=FX):              # x from the middle, in rows; y in rows
        d.polygon([((about + x * ASPECT) * BIG, y * BIG) for x, y in pts], fill=255 * on)

    def oval(x, y, rx, ry, on=1, about=FX):
        d.ellipse([(about + (x - rx) * ASPECT) * BIG, (y - ry) * BIG, (about + (x + rx) * ASPECT) * BIG, (y + ry) * BIG], fill=255 * on)
    # the moon
    oval(0, 25.5, 5.6, 5.6, about=86)
    # the tail, round to the right, with a pale tip
    lift = 2.5 * tail
    poly([(3, 55.5), (6, 49), (11, 46), (15, 45 - lift), (19, 41 - lift), (21.5, 36.5 - lift), (23.5, 42 - lift), (22.5, 49 - lift / 2), (18, 54), (12, 55.8), (4, 55.9)])
    poly([(17, 41.2 - lift), (19.6, 44.4 - lift), (21.6, 42.6 - lift), (24.5, 45.6 - lift), (24.5, 44.4 - lift), (21.6, 41.4 - lift), (19.6, 43.2 - lift), (17.4, 40.2 - lift)], 0)
    # the body
    poly([(-5.5, 34), (5.5, 34), (7.5, 41), (9.5, 47), (10, 52), (8.5, 55.9), (-8.5, 55.9), (-10, 52), (-9.5, 47), (-7.5, 41)])
    poly([(9.2, 45.5), (10.6, 47.5), (11, 52), (9.6, 55.9), (8.7, 55.9), (10, 52), (9.7, 48)], 0)
    # the ruff and the front legs
    poly([(-5.2, 35.5), (0, 44.5), (5.2, 35.5), (6.2, 37), (0, 46.4), (-6.2, 37)], 0)
    poly([(-0.5, 47.5), (0.5, 47.5), (0.5, 56), (-0.5, 56)], 0)
    poly([(-5.2, 46.5), (-4.4, 46.5), (-4.2, 56), (-5, 56)], 0)
    poly([(4.4, 46.5), (5.2, 46.5), (5, 56), (4.2, 56)], 0)
    # the head
    poly([(-9.6, 17.6), (-8, 17.8), (-4, 21.8), (0, 21), (4, 21.8), (8, 17.8), (9.6, 17.6), (10.2, 24), (11, 28.6), (6.6, 32.4), (2, 36.6), (-2, 36.6), (-6.6, 32.4), (-11, 28.6), (-10.2, 24)])
    poly([(-8.4, 19.6), (-8.6, 23), (-5.6, 22.6)], 0)
    poly([(8.4, 19.6), (8.6, 23), (5.6, 22.6)], 0)
    out = im.resize((W, H), Image.BOX).point(lambda v: 255 * (v > 127))
    px = out.load()

    def dots(x, y, art, on=None):               # "#" is lit, "-" is dark, "." is left alone
        for j, r in enumerate(art.split()):
            for i, ch in enumerate(r):
                if ch != "." and 0 <= x + i < W and 0 <= y + j < H:
                    px[x + i, y + j] = 255 * (ch == "#")
    # The console shows every other line of a strip, so a thing one row high is half gone: the eyes and the nose are big.
    for j, r in enumerate(("....... ....... ------. .------" if eyes == "shut" else "--..... -----.. ------- .------ ..----.").split()):
        for i, ch in enumerate(r):
            if ch == "-":
                px[FX - 10 + i, 24 + j] = px[FX + 9 - i, 24 + j] = 0
    if eyes != "shut":                          # the light in each eye, which says where it looks
        at = -2 if eyes == "aside" else 0
        for x in (FX - 7 + at, FX + 5 + at):
            for y in (26, 27):
                px[x, y] = px[x + 1, y] = 255
    # the cheeks, and the nose
    for x, y in ((9, 30), (8, 30), (7, 31), (6, 31), (6, 32), (5, 32), (5, 33), (4, 33), (4, 34), (3, 34)):
        px[FX - 1 - x, y] = px[FX + x, y] = 0
    dots(FX - 2, 31, "---- ---- .--.")
    # the ship
    dots(1, 33, """
...........##...........
...........#............
......#....#....#.......
......#..#####..#.......
......#..#####..#.......
....#####.....#####.....
....#####.####.####.....
.........######.........
...######.#####.#####...
...######.......#####...
...######.#####.######..
.........#######........
..#######.#####.######..
..#######.......#######.
......#....#....#.......
......#....#....#.......
#.....#....#....#.....##
####..#....#....#..#####
########################
.######################.
.##-##-##-##-##-##-####.
..####################..
...###################..
""")
    # the letter, open, with its seal
    dots(29, 44, """
.....#.....
....###....
...##.##...
..##...##..
.##-----##.
###########
#-#######-#
##-#####-##
###--#--###
####---####
#####-#####
###########
""")
    for y in range(56, H):                     # the wall, and the water
        for x in range(W):
            wall = 27 <= x < 87
            if wall:
                v = y in (56, 57) or (y != 60 and (x + (8 if y > 60 else 0)) % 16 != 4)
            else:
                v = y in (57, 60) and (x * 3 + y * 5 + twinkle * 4) % 11 < 6
            px[x, y] = 255 * v
    for x, y in ((34, 23), (91, 40), (74, 21), (6, 24), (22, 28)):
        dots(x, y, ".#. ### .#." if (x + twinkle) % 3 else "... .#. ...")
    return out


LETTERS = {                                     # 13 by 12. R, O and N are ARCANON's
    "E": "############# ############# ###.......... ###.......... ###.......... ##########... ##########... ###.......... ###.......... ###.......... ############# #############",
    "S": "..#########.. .###########. ###.......### ###.......... ###.......... .##########.. ..##########. ..........### ..........### ###.......### .###########. ..#########..",
    "P": "###########.. ############. ###.......### ###.......### ###.......### ############. ###########.. ###.......... ###.......... ###.......... ###.......... ###..........",
    "R": "###########.. ############. ###.......### ###.......### ###.......### ############. ###########.. ###...###.... ###....###... ###.....###.. ###......###. ###.......###",
    "O": "..#########.. .###########. ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### .###########. ..#########..",
    "N": "###.......### ####......### #####.....### ######....### ###.###...### ###..###..### ###...###.### ###....###### ###.....##### ###......#### ###.......### ###.......###",
}
NAME, NAME_ROW = "ESPERON", 2
HUE = [0x1E, 0x1E, 0x1C, 0x2C, 0x2A, 0x2A, 0x1E, 0x1C, 0x1C, 0x2C, 0x2C, 0x2A, 0x3A, 0x3A, 0x38, 0x38, 0x38, 0x36, 0x36, 0x8A, 0x86]
SCENE = 6                                       # the first colour under the name: after fire a rainbow runs through these
EYES = ("open", "shut", "aside")                # picture = eyes + 3 when the tail is up
LOOKS = [(0, 150), (1, 7), (0, 90), (2, 70), (0, 40), (1, 6), (0, 9), (1, 6), (0, 120), (2, 45)]
SAY = ["FIRE: TAKE A CARD", "DOWN: HOW IT WORKS", "THE LETTER IS OPEN.", "LEFT, RIGHT: CHOOSE", "THE FOX READ IT FIRST."]
GAME = "THE GAME OF HOPE"                       # said when a game is chosen, and then the lines take turns again
OPTIONS = ["< YOUR FORTUNE >", "< ONE PLAYER >", "< TWO PLAYERS >"]


def picture(n):
    im = draw(EYES[n % 3], n // 3, n // 3)
    for i, ch in enumerate(NAME):               # 7 letters of 12 and a gap: each loses a dot from its middle
        for y, row in enumerate(LETTERS[ch].split()):
            for x, v in enumerate(row[:6] + row[7:]):
                if v == "#":
                    im.putpixel((3 + i * 13 + x, NAME_ROW + y), 255)
    return [[int(im.getpixel((x, y)) > 0) for x in range(W)] for y in range(H)]


def main(out):
    from data import say, table
    from ink import does, ink
    assert all(map(does, OPTIONS))
    head = "; Made by tools/title.py. Do not edit.\n"
    for n in range(6):
        g = picture(n)                          # a strip of 8 dots is 63 bytes, the bottom row first, and one over: four to a page
        with open(os.path.join(out, f"title_pic{n}.inc"), "w") as f:
            f.write(head + "".join(table("", [sum(v << (7 - i) for i, v in enumerate(row[k:k + 8])) for row in reversed(g)] + [0]) for k in range(0, W, 8)))
    with open(os.path.join(out, "title_zone.inc"), "w") as f:
        f.write(head + f"TI_ZONES = {len(HUE)}\nTI_SCENE = {SCENE}\n" + table("", [y // 3 for y in reversed(range(H))]))
    with open(os.path.join(out, "title_say.inc"), "w") as f:
        f.write(head + f"TI_SAYS = {len(SAY)}\nTI_LOOKS = {len(LOOKS)}\n" + table("TiHue", HUE) + table("TiLook", [a for a, _ in LOOKS]) + table("TiLong", [b for _, b in LOOKS])
                + table("TiInk", [ink(t) for t in SAY + [GAME]]) + "TiWords\n" + "".join(map(say, SAY + [GAME] + OPTIONS)))


def look(path, scale=3):
    from palette import rgb
    im = Image.new("RGB", (3 * 100, 2 * 70))
    for n in range(6):
        for y, row in enumerate(picture(n)):
            for x, v in enumerate(row):
                if v:
                    im.putpixel((n % 3 * 100 + x, n // 3 * 70 + y), rgb(HUE[y // 3]))
    im.resize((int(im.width * 1.71 * scale), im.height * 2 * scale), 0).save(path)


if __name__ == "__main__":
    look(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3) if sys.argv[1].endswith(".png") else main(sys.argv[1])
