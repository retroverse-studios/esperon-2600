// A reading from its 20 digits. The cartridge's QR code carries the same (src/qr.inc, tools/qr.py):
// three by chance, 1 for the gentleman or 2 for the lady, and the eight cards around, 01 to 36, a pair at
// a time. Each digit after the third has the scrambled one before it and the one three before added, less the
// tens. That keeps a link from being read at a glance. It is not a lock: whoever has the link can open it.
import D from "./data.js";

const ten = (v) => ((v % 10) + 10) % 10;
export function link(me, around, key = [0, 0, 0].map(() => Math.floor(Math.random() * 10))) {
  const out = [...key];
  for (const v of [me - 27, ...around.flatMap((c) => [Math.floor(c / 10), c % 10])]) out.push(ten(v + out.at(-1) + out.at(-3)));
  return out.join("");
}

// { me, around }, or null if no cartridge could have dealt it
export function parse(t) {
  if (typeof t !== "string" || !/^\d{20}$/.test(t)) return null;
  const c = [...t].map(Number), p = c.slice(3).map((v, i) => ten(v - c[i + 2] - c[i])), me = p[0] + 27;
  const around = [1, 3, 5, 7, 9, 11, 13, 15].map((i) => p[i] * 10 + p[i + 1]);
  const all = new Set([me, ...around]);
  return (me === 28 || me === 29) && all.size === 9 && around.every((n) => n >= 1 && n <= 36) ? { me, around } : null;
}

export const card = (n) => ({ number: n, name: D.names[n - 1], means: D.means[n - 1] });

// What it says: { me, square: nine cards as they lay, row by row, parts: [{ name, lies, cards, says }], tries }
export function tell(t) {
  const { me, around: a } = parse(t);
  return { me: card(me), square: [a[1], a[2], a[3], a[0], me, a[6], a[5], a[4], a[7]].map(card),
    parts: D.places.map((p, i) => ({ ...p, cards: [card(a[2 * i]), card(a[2 * i + 1])], says: `${D.things[a[2 * i] - 1]} ${D.colours[a[2 * i + 1] - 1]}` })),
    tries: D.tries[a[6] - 1] };
}
