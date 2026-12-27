// The web page's readings against the cartridge's Python, and the shelf that keeps them.
//   node tests/test_report.mjs [HOW MANY READINGS]
import { execFileSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parse, tell, link } from "../site/report/reading.js";
import { put, take, back, read, merge, pack, MOST } from "../site/report/shelf.js";

const root = join(dirname(fileURLToPath(import.meta.url)), ".."), same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
let ok = true;
const say = (good, text) => { ok &&= good; console.log((good ? "  ok    " : "  FAIL  ") + text); };
const flat = (s) => s.toUpperCase();

const cases = JSON.parse(execFileSync("python3", ["tools/web_data.py", "--cases", process.argv[2] || "3000"], { cwd: root, maxBuffer: 1 << 28 }));
const wrong = cases.filter((c) => {
  const t = tell(c.code), all = t.parts.flatMap((p) => p.cards), [k0, k1, k2, k3, k4, k5, k6, k7] = c.around;
  return !(same(parse(c.code), { me: c.me, around: c.around }) && link(c.me, c.around, c.key) === c.code && same(all.map((x) => x.number), c.around)
    && same(all.map((x) => flat(x.name)), c.names) && same(all.map((x) => flat(x.means)), c.means) && same(t.parts.map((p) => flat(p.says)), c.says) && flat(t.tries) === c.try
    && same(t.square.map((x) => x.number), [k1, k2, k3, k0, c.me, k6, k5, k4, k7]));
});
say(!wrong.length, `${cases.length} readings: the nine cards as they lay, the four sentences, what each card means and what to try ${wrong.slice(0, 2).map((c) => c.code)}`);
say(Array.from({ length: 36 }, (_, i) => `${i + 1}`).concat([1, 2, 3, 4, 5].map((n) => `sign-${n}`)).every((n) => existsSync(join(root, "site/img/cards", `${n}.png`))), "every card and sign has its picture");
const some = [1, 2, 3, 4, 5, 6, 7, 8];
say(["", cases[0].code.slice(1), cases[0].code + "0", "abc", null, 5, link(30, some), link(28, [1, 1, 2, 3, 4, 5, 6, 7]), link(28, [28, 2, 3, 4, 5, 6, 7, 8]), link(28, [0, 2, 3, 4, 5, 6, 7, 8]), link(28, [37, 2, 3, 4, 5, 6, 7, 8])].every((t) => !parse(t)), "readings no cartridge could deal are refused");
say(new Set(Array.from({ length: 50 }, () => link(28, some))).size > 30 && Array.from({ length: 50 }, () => link(28, some)).every((t) => same(parse(t), { me: 28, around: some })), "the same cards make a different link each time, and it reads back the same");

const box = { m: {}, getItem(k) { return this.m[k] ?? null; }, setItem(k, v) { this.m[k] = String(v); } }, valid = (t) => !!parse(t);
const a = put(box, "t", { code: cases[0].code, asked: " Cake? " }), b = put(box, "t", { code: cases[1].code });
say(same(read(box, "t").map((r) => r.id), [b.id, a.id]) && a.asked === "Cake?", "saved readings are listed, the newest first");
put(box, "t", { ...a, asked: "More cake?" });
say(read(box, "t").length === 2 && read(box, "t").find((r) => r.id === a.id).asked === "More cake?", "saving again changes the one there");
const file = pack("t", read(box, "t"), (r) => tell(r.code)), gone = take(box, "t", a.id);
say(gone && read(box, "t").length === 1, "one is deleted");
back(box, "t", gone);
say(read(box, "t").length === 2 && read(box, "t")[1].id === a.id, "and put back where it was");
take(box, "t", a.id);
say(same(merge(box, "t", file, valid), { added: 1, had: 1, bad: 0 }) && read(box, "t").length === 2, "the archive brings it back, and nothing twice");
const evil = JSON.stringify({ reports: [{ id: 5, code: a.code }, { id: "x", code: "1111111" }, { id: "y", code: a.code, asked: "n".repeat(500), extra: "<b>" }, { id: "z" }, null] });
const got = merge(box, "t", evil, valid), y = read(box, "t").find((r) => r.id === "y");
say(got.added === 1 && got.bad === 4 && y.asked.length <= MOST && !("extra" in y), "an archive's bad lines are left out");
let threw = 0;
for (const t of ["not a file", "{}", "[]"]) try { merge(box, "t", t, valid); } catch { threw++; }
say(threw === 3, "a file that is not an archive is refused");
box.m.t = "broken{";
say(read(box, "t").length === 0, "storage that cannot be read is an empty shelf");
process.exit(ok ? 0 : 1);
