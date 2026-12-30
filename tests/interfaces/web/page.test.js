// Run with: node --test tests/interfaces/web/
import assert from "node:assert/strict";
import { test } from "node:test";

// The widths of letters are measured in the browser. Here every letter is as wide as the next.
globalThis.document = { createElement: () => ({ getContext: () => null }) };
const from = (name) => import(`../../../src/second_self/interfaces/web/static/${name}.js`);
const [{ layOut, shore }, { aroundFile, aroundWork }, { Ties }, { cover, shortened, widthOf }, { keepAnchors, readAnchors }] = await Promise.all(["islands", "around", "ties", "labels", "anchors"].map(from));

const [WIDE, HIGH] = [1280, 660];
const SIZES = [45, 25, 16, 12, 12, 11, 7, 4, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1];
const work = (id, project, quiet_for = 0, messages = 1) => ({ id, project, quiet_for, messages, layer: "archive", name: id, warmth: 0, last_at: 0, pinned: false, unfinished: false });
const many = SIZES.flatMap((size, p) => Array.from({ length: size }, (_, n) => work(`p${p}w${n}`, `d:/projects/project-${p}`, n, 1 + ((n * 7) % 20))));
const tie = (one, other, strength = 1, files = ["src/a.py"]) => ({ one, other, strength, files });
const ties = SIZES.flatMap((size, p) => Array.from({ length: size - 1 }, (_, n) => tie(`p${p}w${n + 1}`, `p${p}w${Math.floor(n / 3)}`)));
const byId = (threads) => new Map(threads.map((thread) => [thread.id, thread]));
const inside = ({ x, y, r }, width, height) => x - r >= 0 && x + r <= width && y - r >= 0 && y + r <= height;

test("every piece of work has its place on the map, and none covers another", () => {
  const { places } = layOut(many, ties, WIDE, HIGH);
  assert.equal(places.size, many.length);
  const dots = [...places.values()];
  assert.ok(dots.every((dot) => inside(dot, WIDE, HIGH)));
  const covering = dots.flatMap((a, n) => dots.slice(n + 1).filter((b) => Math.hypot(a.x - b.x, a.y - b.y) < a.r + b.r));
  assert.equal(covering.length, 0);
});

test("each project is one island, and work of another project is never on it", () => {
  const { places, islands } = layOut(many, ties, WIDE, HIGH);
  assert.equal(islands.length, SIZES.length);
  const boxes = islands.map(({ ids }) => {
    const on = ids.map((id) => places.get(id));
    const [left, top] = [Math.min(...on.map(({ x, r }) => x - r)), Math.min(...on.map(({ y, r }) => y - r))];
    return { x: left, y: top, w: Math.max(...on.map(({ x, r }) => x + r)) - left, h: Math.max(...on.map(({ y, r }) => y + r)) - top };
  });
  boxes.forEach((box, n) => assert.ok(boxes.slice(n + 1).every((other) => !cover(box, other))));
});

test("work that used the same files is closer together than other work", () => {
  const { places } = layOut(many, ties, WIDE, HIGH);
  const away = (one, other) => Math.hypot(places.get(one).x - places.get(other).x, places.get(one).y - places.get(other).y);
  const mean = (all) => all.reduce((sum, value) => sum + value, 0) / all.length;
  const tied = ties.filter(({ one }) => one.startsWith("p0w"));
  const others = tied.map((_, n) => away(`p0w${n}`, `p0w${(n + 22) % 45}`));
  assert.ok(mean(tied.map(({ one, other }) => away(one, other))) < 0.7 * mean(others));
});

test("the same work is always in the same place, in whatever order it comes", () => {
  assert.deepEqual(layOut(many, ties, WIDE, HIGH).places.get("p0w9"), layOut([...many].reverse(), ties, WIDE, HIGH).places.get("p0w9"));
});

const moved = (before, after) => before.islands.map(({ project, x, y }) => {
  const now = after.islands.find((island) => island.project === project);
  return Math.hypot(now.x - x, now.y - y);
});

test("one more piece of work leaves every island where it was", () => {
  const before = layOut(many, ties, WIDE, HIGH);
  for (const project of ["d:/projects/project-1", "d:/projects/project-9", "d:/projects/new"]) {
    const after = layOut([...many, work("new", project)], [...ties, tie("new", "p1w0")], WIDE, HIGH, before.anchors);
    assert.ok(Math.max(...moved(before, after)) < 60, `${project}: ${Math.max(...moved(before, after))}`);
    assert.deepEqual(after.anchors.get("d:/projects/project-0"), before.anchors.get("d:/projects/project-0"));
  }
});

test("the islands get new places when the old ones would keep everything small", () => {
  const few = many.filter(({ project }) => !/-[01]$/.test(project));
  const corner = new Map(few.map(({ project }, n) => [project, { x: 0.45 + (n % 5) / 50, y: 0.5 }]));
  const { anchors, islands } = layOut(few, ties, WIDE, HIGH, corner);
  assert.equal(islands.length, SIZES.length - 2);
  assert.notDeepEqual(anchors, corner);
});

test("each size of window has its own places, and a new size starts from the last one", () => {
  const kept = new Map();
  globalThis.localStorage = { getItem: (key) => kept.get(key) ?? null, setItem: (key, value) => kept.set(key, value) };
  assert.equal(readAnchors(1280, 660).size, 0);
  const [wide, narrow] = [new Map([["d:/p", { x: 0.2, y: 0.5 }]]), new Map([["d:/p", { x: 0.5, y: 0.9 }]])];
  keepAnchors(1280, 660, wide);
  assert.deepEqual(readAnchors(358, 700), wide);
  keepAnchors(358, 700, narrow);
  assert.deepEqual(readAnchors(1284, 655), wide);
  assert.deepEqual(readAnchors(358, 700), narrow);
});

test("a phone has room for all of it, and so has an empty memory", () => {
  const { places } = layOut(many, ties, 358, 520);
  assert.equal(places.size, many.length);
  assert.deepEqual(layOut([], [], WIDE, HIGH), { places: new Map(), islands: [], anchors: new Map() });
  assert.equal(layOut([work("a", "d:/p")], [], WIDE, HIGH).places.size, 1);
});

test("the line around an island has every dot in it", () => {
  const dots = [[0, 0], [10, 0], [10, 10], [0, 10], [5, 5]].map(([x, y]) => ({ x, y, r: 1 }));
  assert.deepEqual(new Set(shore(dots).map(({ x, y }) => `${x} ${y}`)), new Set(["0 0", "10 0", "10 10", "0 10"]));
  assert.equal(shore(dots.slice(0, 1))[0], dots[0]);
});

test("in front of work, the closest is at the top and what is behind it follows", () => {
  const threads = byId(["me", "near", "far", "behind", "loose"].map((id) => work(id, "d:/p")));
  const { places, lines, left } = aroundWork("me", threads, new Ties({ ties: [tie("me", "far", 1), tie("near", "me", 5), tie("near", "behind", 2)], files: [] }), 900, 600);
  assert.deepEqual([...places.keys()].sort(), ["behind", "far", "me", "near"]);
  assert.deepEqual([places.get("me").x, places.get("me").y], [450, 300]);
  assert.ok(places.get("near").y < 300 && Math.abs(places.get("near").x - 450) < 1);
  assert.deepEqual([places.get("near").step, places.get("behind").step], [1, 2]);
  assert.deepEqual(lines.map(({ one, other, step }) => [one, other, step]), [["me", "near", 1], ["near", "behind", 2], ["me", "far", 1]]);
  assert.equal(left, 0);
});

test("what there is no room for around work is counted", () => {
  const others = Array.from({ length: 14 }, (_, n) => `o${n}`);
  const all = new Ties({ ties: others.map((id, n) => tie("me", id, n)), files: [] });
  const threads = byId(["me", ...others].map((id) => work(id, "d:/p")));
  assert.equal(aroundWork("me", threads, all, 900, 600).left, 5);
  assert.equal(aroundWork("me", threads, all, 360, 520).left, 8);
});

test("around a file, the latest work is at the top", () => {
  const threads = byId([work("old", "d:/p", 90), work("new", "d:/p", 1), work("older", "d:/p", 200)]);
  const { places } = aroundFile(["old", "new", "older", "gone"], threads, 900, 600);
  assert.deepEqual([...places.keys()], ["new", "old", "older"]);
  assert.ok(places.get("new").y < 300);
});

test("ties are found from both sides, the strongest first", () => {
  const all = new Ties({ ties: [tie("a", "b", 1), tie("c", "a", 3)], files: [{ path: "src/a.py", threads: ["a", "b"] }] });
  assert.deepEqual(all.of("a").map(({ id }) => id), ["c", "b"]);
  assert.deepEqual(all.of("nobody"), []);
  assert.deepEqual(all.users.get("src/a.py"), ["a", "b"]);
});

test("a long name is cut between two words", () => {
  const said = shortened("make the login page remember who you are", 100, 12, 400);
  assert.ok(widthOf(said, 12, 400) <= 100);
  assert.match(said, /^make the \w+…$/);
  assert.equal(shortened("short", 100, 12, 400), "short");
});
