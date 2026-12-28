// report.html: the digits after the # become the cartridge's reading, and readings are kept on a shelf in the browser.
import { parse, tell, link, card } from "./reading.js";
import * as shelf from "./shelf.js";

const KEY = "esperon-2600-readings", $ = (id) => document.getElementById(id);
const valid = (t) => !!parse(t);
let box = null, shown = null;               // shown: { id, code, asked }
try { box = window.localStorage; } catch { /* a browser may refuse */ }

function el(tag, text, props) {             // text is always text: a question may hold anything
  const e = document.createElement(tag);
  if (text) e.textContent = text;
  return Object.assign(e, props);
}
function say(text, label, act) {
  const n = $("notice");
  n.replaceChildren(document.createTextNode(text));
  if (label) n.append(Object.assign(el("button", label, { type: "button" }), { onclick: () => { n.hidden = true; act(); } }));
  n.hidden = false;
}
const inside = (r) => tell(r.code).parts.map((p) => p.cards[0].name.replace("The ", "")).join(", ");

// ---------------------------------------------------------------- the reading
function picture(c, small) {
  const f = el("figure", "", { className: "card" });
  f.append(el("img", "", { src: `img/cards/${c.number}.png`, width: 32, height: 28, alt: small ? "" : c.name }), el("figcaption", c.name.replace("The ", "")));
  return f;
}
function sign(n) { return el("img", "", { src: `img/cards/sign-${n}.png`, width: 6, height: 8, alt: "", className: "sign" }); }
function part(p, i) {
  const s = el("section", "", { className: `pair part-${i + 1}` }), two = el("div", "", { className: "two" }), d = el("div"), h = el("h2");
  h.append(sign(i + 1), document.createTextNode(p.name));
  two.append(...p.cards.map((c) => picture(c, true)));
  const ul = el("ul");
  p.cards.forEach((c) => { const li = el("li"); li.append(el("b", c.name), document.createTextNode(": " + c.means)); ul.append(li); });
  d.append(h, el("p", p.says, { className: "says" }), ul, el("p", p.lies + ".", { className: "small" }));
  s.append(two, d);
  return s;
}
function draw() {
  const r = shown;
  $("report").hidden = !r;
  $("big").href = "https://esperon.retroverse.studio/" + (r ? "#" + r.code : "");
  $("howto").hidden = !!r;
  if (!r) return;
  const t = tell(r.code);
  $("title").textContent = r.asked || "Your fortune";
  document.title = `${r.asked || "Your fortune"}: ESPERON for the Atari 2600`;
  $("asked").value = r.asked || "";
  $("square").replaceChildren(...t.square.map((c) => { const f = picture(c); if (c.number === t.me.number) f.classList.add("you"); return f; }));
  $("who").textContent = `${t.me.name} in the middle is you.`;
  $("parts").replaceChildren(...t.parts.map(part));
  $("tries").textContent = t.tries;
  $("sharing").hidden = $("copying").hidden = false;
  $("copied").textContent = "";
}

// ---------------------------------------------------------------- the shelf
function stock() {
  const all = box ? shelf.read(box, KEY).filter((r) => r && valid(r.code)) : [];
  $("none").hidden = all.length > 0;
  $("export").disabled = !all.length;
  $("list").replaceChildren(...all.map((r) => {
    const li = el("li"), d = el("div"), a = el("a", r.asked || inside(r), { href: "#" + r.code });
    a.onclick = (e) => { e.preventDefault(); open(r); };
    d.append(a, el("small", (r.asked ? inside(r) + ". " : "") + "Saved " + new Date(r.saved).toLocaleDateString()));
    const b = el("button", "Delete", { type: "button" });
    b.setAttribute("aria-label", "Delete " + (r.asked || inside(r)));
    b.onclick = () => {
      const gone = shelf.take(box, KEY, r.id);
      if (shown && shown.id === r.id) shown.id = null;
      stock();
      if (gone) say(`Deleted: ${r.asked || inside(r)}`, "Undo", () => { shelf.back(box, KEY, gone); if (shown && !shown.id && shown.code === r.code) shown.id = r.id; stock(); });
    };
    li.append(d, b);
    return li;
  }));
  return all;
}
function open(r) {
  shown = { ...r };
  history.pushState(null, "", "#" + r.code);
  $("notice").hidden = true;
  draw();
  scrollTo(0, 0);
  $("title").focus({ preventScroll: true });
}
function fromLink() {
  const t = location.hash.slice(1);
  shown = null;
  $("notice").hidden = true;
  if (/^\d+$/.test(t)) {
    if (valid(t)) shown = (box && shelf.read(box, KEY).find((r) => r.code === t)) || { id: null, code: t, asked: "" };
    else say("That link does not hold a reading this page knows. Try pointing the camera at the code again.");
  }
  draw();
}

$("keep").onsubmit = (e) => {
  e.preventDefault();
  try {
    shown = shelf.put(box, KEY, { ...shown, asked: $("asked").value });
    draw();
    stock();
    say("Saved on this device.");
  } catch { say("This browser will not store anything for this page, so the reading cannot be saved. You can still print it, or keep the link."); }
};
$("print").onclick = () => print();

// ---------------------------------------------------------------- cards from a real pack, as they lie
const SPOTS = [["Above, left", 1], ["Above", 2], ["Above, right", 3], ["Left", 0], ["You", null], ["Right", 6], ["Below, left", 5], ["Below", 4], ["Below, right", 7]];
SPOTS.forEach(([text, at], i) => {
  const l = el("label", text), c = el("select"), all = at === null ? [28, 29] : Array.from({ length: 36 }, (_, n) => n + 1);
  all.forEach((n) => c.append(el("option", `${n} ${card(n).name.replace("The ", "")}`, { value: n })));
  c.value = at === null ? 28 : i + 1;
  l.append(c);
  $("spots").append(l);
});
$("lay").onsubmit = (e) => {
  e.preventDefault();
  const took = [...$("spots").querySelectorAll("select")].map((c) => +c.value), around = [];
  SPOTS.forEach(([, at], i) => { if (at !== null) around[at] = took[i]; });
  const twice = took.find((n, i) => took.indexOf(n) < i);
  if (twice) return say(`${card(twice).name} is there twice. A pack has only one of each.`), $("notice").scrollIntoView({ block: "center" });
  open({ id: null, code: link(took[4], around), asked: "" });
};

// ---------------------------------------------------------------- the archive
$("export").onclick = () => {
  const a = el("a", "", { download: `esperon-readings-${new Date().toISOString().slice(0, 10)}.json` });
  a.href = URL.createObjectURL(new Blob([shelf.pack(KEY, stock(), (r) => tell(r.code))], { type: "application/json" }));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
};
$("import").onclick = () => $("file").click();
$("file").onchange = async () => {
  const f = $("file").files[0];
  $("file").value = "";
  if (!f) return;
  try {
    const n = shelf.merge(box, KEY, await f.text(), valid);
    stock();
    say(`${n.added} added` + (n.had ? `, ${n.had} already here` : "") + (n.bad ? `, ${n.bad} could not be read` : "") + ".");
  } catch { say("That file is not an archive from this page, or the browser will not store it. Nothing was changed."); }
};
addEventListener("hashchange", fromLink);
addEventListener("popstate", fromLink);
fromLink();
stock();

$("copy").addEventListener("click", () => {
  const link = location.origin + location.pathname + "#" + shown.code;
  const say = (t) => { $("copied").textContent = t; };
  if (!navigator.clipboard) return say("Copy the address at the top of the browser.");
  navigator.clipboard.writeText(link).then(() => say("Copied."), () => say("Copy the address at the top of the browser."));
});
