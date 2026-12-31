// Run with: node --test tests/interfaces/web/
import assert from "node:assert/strict";
import { test } from "node:test";

// The widths of letters are measured in the browser. Here every letter is as wide as the next.
globalThis.document = { createElement: () => ({ getContext: () => null }) };
globalThis.location = { hash: "" };
const from = (name) => import(`../../../src/second_self/interfaces/web/static/${name}.js`);
const [{ isIn, layOut }, { aroundFile, aroundWork }, { Ties }, { cover, shortened, widthOf }, { tabBox }, { tabsOf }, { Looking }, { WHOLE, closer, moved: panned, onto, seen }, { colourOf, heatOf }] = await Promise.all(["circles", "around", "ties", "labels", "marks", "tabs", "sight", "camera", "heat"].map(from));

const [WIDE, HIGH] = [1280, 660];
const SIZES = [45, 25, 16, 12, 12, 11, 7, 4, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1];
const work = (id, project, quiet_for = 0, messages = 1) => ({ id, project, quiet_for, messages, layer: "archive", name: id, warmth: 0, last_at: 0, pinned: false, unfinished: false });
const many = SIZES.flatMap((size, p) => Array.from({ length: size }, (_, n) => work(`p${p}w${n}`, `d:/projects/project-${p}`, n, 1 + ((n * 7) % 20))));
const tie = (one, other, strength = 1, files = ["src/a.py"]) => ({ one, other, strength, files });
const byId = (threads) => new Map(threads.map((thread) => [thread.id, thread]));
const inside = ({ x, y, r }, width, height) => x - r >= 0 && x + r <= width && y - r >= 0 && y + r <= height;

const SIZES_OF_PAGE = [[WIDE, HIGH], [900, 600], [390, 500]];
const out = (layout, { x, y }) => Math.hypot(x - layout.middle.x, y - layout.middle.y);

for (const [width, height] of SIZES_OF_PAGE) test(`all work is on a page of ${width} by ${height}, and none hides another`, () => {
  const { places } = layOut(many, width, height);
  assert.equal(places.size, many.length);
  const dots = [...places.values()];
  assert.ok(dots.every((dot) => inside(dot, width, height)));
  const hidden = dots.flatMap((a, n) => dots.slice(n + 1).filter((b) => Math.hypot(a.x - b.x, a.y - b.y) < Math.max(a.r, b.r)));
  assert.equal(hidden.length, 0);
});

test("the middle is now, and work is further out the more messages went to other work since", () => {
  const layout = layOut([work("now", "d:/p", 0), work("near", "d:/p", 5), work("far", "d:/q", 60), work("old", "d:/p", 900)], WIDE, HIGH);
  const away = ["now", "near", "far", "old"].map((id) => out(layout, layout.places.get(id)));
  assert.equal(away[0], 0);
  assert.deepEqual([...away].sort((a, b) => a - b), away);
  assert.ok(Math.abs(away[3] - layout.edge) < 1);
  assert.deepEqual(layout.circles.map(({ messages }) => messages), [10, 50, 200]);
  assert.ok(layout.circles[0].r > away[1] && layout.circles[0].r < away[2]);
});

test("making room moves no work to another circle", () => {
  const layout = layOut(many, WIDE, HIGH);
  const ten = layout.circles.find(({ messages }) => messages === 10).r;
  for (const { id, quiet_for } of many.filter((one) => one.quiet_for === 10)) assert.ok(Math.abs(out(layout, layout.places.get(id)) - ten) <= 10.01, `${id} ${quiet_for}`);
});

test("each project has its own direction, and its work never leaves it", () => {
  const { places, slices, middle } = layOut(many, WIDE, HIGH);
  assert.equal(slices.length, SIZES.length);
  for (const slice of slices) for (const id of slice.ids) {
    const { x, y } = places.get(id);
    if (x !== middle.x || y !== middle.y) assert.ok(isIn(slice, Math.atan2(y - middle.y, x - middle.x)), id);
  }
  assert.ok(slices.reduce((sum, { span }) => sum + span, 0) < 2 * Math.PI);
});

test("the same work is always in the same place, in whatever order it comes", () => {
  assert.deepEqual(layOut(many, WIDE, HIGH).places.get("p0w9"), layOut([...many].reverse(), WIDE, HIGH).places.get("p0w9"));
});

test("an empty memory has a map too, and so has one with a single piece of work", () => {
  assert.deepEqual([layOut([], WIDE, HIGH).places.size, layOut([], WIDE, HIGH).slices], [0, []]);
  const { places, middle } = layOut([work("a", "d:/p")], WIDE, HIGH);
  assert.deepEqual([places.get("a").x, places.get("a").y], [middle.x, middle.y]);
});

const LENS = (width, height) => ({ x: width - 60, y: height - 110, w: 60, h: 110 });
const tabsAt = (layout, camera, width, height) => {
  const places = new Map([...layout.places].map(([id, place]) => [id, seen(camera, place)]));
  return { places, tabs: tabsOf(layout, camera, places, { width, height, lens: LENS(width, height) }, (_, isAt) => isAt && camera.close > 1.5) };
};

test("every project has its name beside the circles, where it covers no work and no other name", () => {
  const layout = layOut(many, WIDE, HIGH);
  const { tabs } = tabsAt(layout, WHOLE, WIDE, HIGH);
  assert.deepEqual(tabs.map(({ project }) => project).sort(), layout.slices.map(({ project }) => project).sort());
  for (const tab of tabs) {
    const box = tabBox(tab);
    assert.ok(box.x >= 0 && box.y >= 0 && box.x + box.w <= WIDE && box.y + box.h <= HIGH, `${tab.project} is on the page`);
    assert.ok(!cover(box, LENS(WIDE, HIGH)), `${tab.project} is not under the buttons`);
    assert.deepEqual(tabs.filter((other) => other !== tab && cover(box, tabBox(other))).map(({ project }) => project), []);
    assert.deepEqual([...layout.places].filter(([, { x, y, r }]) => cover(box, { x: x - r, y: y - r, w: 2 * r, h: 2 * r })).map(([id]) => id), []);
  }
});

test("wherever you go, the project you are at has its name on the page, with the way to its memories", () => {
  for (const [width, height] of SIZES_OF_PAGE) {
    const layout = layOut(many, width, height);
    for (const { project, ids } of layout.slices) {
      const camera = onto(ids.map((id) => layout.places.get(id)), { width, height }, { top: 0, bottom: height });
      const { tabs } = tabsAt(layout, camera, width, height);
      const box = tabBox(tabs.find((tab) => tab.project === project) ?? assert.fail(`${project} has no name at ${width}`));
      assert.ok(box.x >= 0 && box.y >= 0 && box.x + box.w <= width && box.y + box.h <= height, project);
      assert.ok(tabs.filter(({ open }) => open).length <= 1);
      assert.ok(tabs.every((tab) => tabs.every((other) => other === tab || !cover(tabBox(tab), tabBox(other)))));
    }
  }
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

test("going to a project shows all of it, in the part of the map that you see, or its middle if it is too long for that", () => {
  const { places, slices } = layOut(many, WIDE, HIGH);
  for (const top of [0, 200]) for (const { project, ids } of slices) {
    const camera = onto(ids.map((id) => places.get(id)), PAGE, { top, bottom: HIGH });
    const on = ids.map((id) => seen(camera, places.get(id)));
    const all = on.every((dot) => inside(dot, WIDE, HIGH) && dot.y - dot.r > top);
    const middle = (Math.min(...on.map(({ y }) => y)) + Math.max(...on.map(({ y }) => y))) / 2;
    assert.ok(all || (top > 0 && Math.abs(middle - (top + HIGH) / 2) < 40), `${project} from ${top}`);
  }
});

test("the likelier you come back to work, the hotter it looks, from grey to orange", () => {
  const chances = [0, 0.0001, 0.001, 0.01, 0.03, 0.1, 0.25, 1];
  const heats = chances.map((warmth) => heatOf({ warmth, layer: warmth < 0.03 ? "archive" : "recent" }));
  assert.deepEqual([...heats].sort((a, b) => a - b), heats);
  assert.deepEqual([heats[0], heats[1], heats.at(-2), heats.at(-1)], [0, 0, 1, 1]);
  assert.ok(heats[2] > 0.1 && heats[2] < heats[3] - 0.1, "old work cools down slowly, and not all at once");
  assert.deepEqual([0, 0.45, 1].map(colourOf), [{ hot: 0, warm: 0 }, { hot: 0, warm: 100 }, { hot: 100, warm: 100 }]);
});

test("what you said is finished is no longer hot, however lately it was", () => {
  assert.ok(heatOf({ warmth: 1, layer: "archive" }) < heatOf({ warmth: 0.031, layer: "recent" }));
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
  assert.equal(heatOf(looking.state.work.threads[0]), 1); // how warm it is was not told, only that it is active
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
