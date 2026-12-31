// Run with: node --test tests/interfaces/web/
import assert from "node:assert/strict";
import { test } from "node:test";

// The widths of letters are measured in the browser. Here every letter is as wide as the next.
globalThis.document = { createElement: () => ({ getContext: () => null }) };
globalThis.location = { hash: "" };
const from = (name) => import(`../../../src/second_self/interfaces/web/static/${name}.js`);
const [{ layOut, shore }, { aroundFile, aroundWork }, { Ties }, { cover, shortened, widthOf }, { keepAnchors, readAnchors }, { giveHues, keepHues, readHues }, { islandNameBox }, { MINE, theirs }, { Looking }, { WHOLE, closer, moved: panned, onto, seen }, { coast, isOnLand }, { backbone }] = await Promise.all(["islands", "around", "ties", "labels", "anchors", "grounds", "marks", "whose", "sight", "camera", "coast", "backbone"].map(from));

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
  assert.equal(readAnchors(1280, 660, MINE).size, 0);
  const [wide, narrow] = [new Map([["d:/p", { x: 0.2, y: 0.5 }]]), new Map([["d:/p", { x: 0.5, y: 0.9 }]])];
  keepAnchors(1280, 660, wide, MINE);
  assert.deepEqual(readAnchors(358, 700, MINE), wide);
  keepAnchors(358, 700, narrow, MINE);
  assert.deepEqual(readAnchors(1284, 655, MINE), wide);
  assert.deepEqual(readAnchors(358, 700, MINE), narrow);
});

for (const [width, high] of [[WIDE, HIGH], [348, 951]]) test(`there is room for the tab of each island, with its lock, when it is ${width} wide`, () => {
  const { places, islands } = layOut(many, ties, width, high);
  const tabs = islands.map((island) => ({ island, box: islandNameBox(island) }));
  for (const { island, box } of tabs) {
    assert.ok(box.x >= 0 && box.y >= 0 && box.x + box.w <= width, `the tab of ${island.project} is on the page`);
    assert.deepEqual(tabs.filter((other) => other.island !== island && cover(box, other.box)).map((other) => other.island.project), []);
    const under = [...places].filter(([, { x, y, r }]) => cover(box, { x: x - r, y: y - r, w: 2 * r, h: 2 * r })).map(([id]) => id);
    assert.deepEqual(under, [], `${island.project} covers work`);
  }
});

test("the map of somebody else is remembered apart from yours", () => {
  const kept = new Map();
  globalThis.localStorage = { getItem: (key) => kept.get(key) ?? null, setItem: (key, value) => kept.set(key, value) };
  const [mine, sam] = [new Map([["app", { x: 1, y: 2 }]]), new Map([["app", { x: 5, y: 6 }]])];
  keepAnchors(1280, 660, mine, MINE);
  keepAnchors(1280, 660, sam, theirs("sam", "Sam"));
  keepHues(new Map([["app", 60]]), theirs("sam", "Sam"));
  assert.deepEqual(readAnchors(1280, 660, MINE), mine);
  assert.deepEqual(readAnchors(1280, 660, theirs("sam", "Sam")), sam);
  assert.equal(readHues(MINE).size, 0);
});

test("the islands closest to each other have different colours", () => {
  const { places, islands } = layOut(many, ties, WIDE, HIGH);
  const hues = giveHues(islands, places, new Map());
  assert.deepEqual([...hues.keys()].sort(), islands.map(({ project }) => project).sort());
  const between = (one, other) => Math.min(...one.ids.flatMap((a) => other.ids.map((b) => Math.hypot(places.get(a).x - places.get(b).x, places.get(a).y - places.get(b).y))));
  for (const island of islands) {
    const [closest] = islands.filter((other) => other !== island).sort((a, b) => between(island, a) - between(island, b));
    assert.notEqual(hues.get(island.project), hues.get(closest.project), `${island.project} looks like ${closest.project}`);
  }
});

test("a project keeps its colour when others come, and when the window is another size", () => {
  const few = many.filter(({ project }) => !/-(0|9)$/.test(project));
  const before = layOut(few, ties, WIDE, HIGH);
  keepHues(giveHues(before.islands, before.places, new Map()), MINE);
  const known = readHues(MINE);
  const after = layOut(many, ties, 358, 700);
  const hues = giveHues(after.islands, after.places, known);
  assert.equal(hues.size, SIZES.length);
  for (const [project, hue] of known) assert.equal(hues.get(project), hue);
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

const PAGE = { width: WIDE, height: HIGH };
const at = ({ x, y }) => ({ x: Math.round(x * 1000) / 1000, y: Math.round(y * 1000) / 1000 });

test("what you point at stays under the pointer when you come closer", () => {
  const dot = { x: 700, y: 300, r: 5 };
  const near = closer(closer(WHOLE, 1.7, dot, PAGE), 1.4, dot, PAGE);
  assert.deepEqual(at(seen(near, dot)), { x: 700, y: 300 });
  assert.ok(seen(near, dot).r > dot.r && seen(near, dot).r < dot.r * near.close, "it grows, but less than the distances");
});

test("you never lose the map: as far away as it goes you see all of it, and it stays on the page", () => {
  assert.deepEqual(closer(closer(WHOLE, 5, { x: 30, y: 600 }, PAGE), 0.01, { x: 900, y: 20 }, PAGE), { close: 1, x: 0, y: 0 });
  for (const far of [-1e6, 1e6]) {
    const { close, x, y } = panned(closer(WHOLE, 4, { x: 0, y: 0 }, PAGE), far, far, PAGE);
    assert.ok(x < WIDE / 2 && x + WIDE * close > WIDE / 2 && y < HIGH / 2 && y + HIGH * close > HIGH / 2);
  }
});

test("going to an island shows all of it, in the part of the map that you see", () => {
  const { places, islands } = layOut(many, ties, WIDE, HIGH);
  for (const inSight of [{ top: 0, bottom: HIGH }, { top: 200, bottom: HIGH }]) for (const { project, ids } of islands) {
    const on = ids.map((id) => seen(onto(ids.map((one) => places.get(one)), PAGE, inSight), places.get(id)));
    assert.ok(on.every((dot) => inside(dot, WIDE, inSight.bottom) && dot.y - dot.r > inSight.top), `${project} from ${inSight.top}`);
  }
});

test("the coast goes through the outermost work, also when there is only one or two of them", () => {
  const dots = [[0, 0], [40, 0], [40, 40], [0, 40], [20, 20]].map(([x, y]) => ({ x, y, r: 1 }));
  const line = coast(dots);
  for (const corner of ["0.0 0.0", "40.0 0.0", "40.0 40.0", "0.0 40.0"]) assert.ok(line.includes(corner), corner);
  assert.ok(!line.includes("20.0 20.0") && !line.includes("NaN"));
  assert.equal(coast(dots.slice(0, 1)), "M0.0 0.0Z");
  assert.equal(coast(dots.slice(0, 2)), "M0.0 0.0L40.0 0.0Z");
  assert.equal(coast([]), "");
  assert.ok(isOnLand(shore(dots), { x: 20, y: 10 }, 5) && isOnLand(shore(dots), { x: 44, y: 20 }, 5) && !isOnLand(shore(dots), { x: 50, y: 20 }, 5));
});

test("from afar the lines say what hangs together, and no more: the strongest ones", () => {
  const threads = byId([...["a", "b", "c"].map((id) => work(id, "d:/p")), ...["x", "y"].map((id) => work(id, "d:/q"))]);
  const all = [tie("a", "b", 5), tie("b", "c", 4), tie("a", "c", 1), tie("a", "x", 1), tie("b", "y", 3), tie("x", "y", 1)];
  assert.deepEqual([...backbone(all, threads)].map(({ one, other }) => one + other).sort(), ["ab", "bc", "by", "xy"]);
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

test("the work of somebody else is read into the same words as yours, and stays the same while nothing changes", async () => {
  const shown = { id: "t1", name: "Login", project: "app", layer: "active", messages: 1, last_at: 5, quiet_for: 0, unfinished: false };
  const agent = { project: "app", working: true, since: 1, work: "t1", work_name: "Login", asked: "", doing: "", helpers: [] };
  const map = { mark: "m1", works: [shown], ties: [], files: [{ path: "app/a.py", works: ["t1"] }] };
  const answers = { "team/look": { chats: true, agents: [agent], map }, "team/chat": { work: shown, messages: [{ id: "1", at: 5, asked: "Do it", outcome: "Done", changed: [], decisions: [] }] }, "team/search": { works: ["t1", "gone"] } };
  const asked = [];
  globalThis.localStorage = { getItem: () => "key" };
  globalThis.fetch = async (address) => {
    const [path, query] = address.replace("/api/", "").split("?");
    asked.push([path, Object.fromEntries(new URLSearchParams(query))]);
    return { ok: true, json: async () => answers[path] };
  };
  const looking = new Looking("sam");
  assert.equal(await looking.look(false), true);
  assert.deepEqual([looking.chats, looking.state.work.threads[0].name, looking.state.tied.files[0].threads, looking.state.agents[0].thread], [true, "Login", ["t1"], "t1"]);
  const before = looking.state;
  answers["team/look"] = { chats: true, agents: [agent], map: null };
  assert.equal(await looking.look(true), false);
  assert.equal(looking.state, before);
  assert.deepEqual(asked.at(-1), ["team/look", { person: "sam", known: "m1", reading: "yes" }]);
  answers["team/look"] = { chats: false, agents: [], map: null };
  assert.equal(await looking.look(false), true);
  assert.deepEqual([looking.chats, looking.state.agents, looking.state.work === before.work], [false, [], true]);
  const { thread, exchanges } = await looking.thread("t1");
  assert.deepEqual([thread.pinned, exchanges[0].outcome], [false, "Done"]);
  assert.deepEqual((await looking.search("do")).map(({ work }) => work.id), ["t1"]);
});
