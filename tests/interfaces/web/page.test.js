// Run with: node --test tests/interfaces/web/
import assert from "node:assert/strict";
import { test } from "node:test";
import { EDGE, layOut } from "../../../src/second_self/interfaces/web/static/layout.js";

const work = (id, project, quiet_for, messages = 1) => ({ id, project, quiet_for, messages, layer: "archive", name: id, warmth: 0, last_at: 0, pinned: false, unfinished: false });
const many = Array.from({ length: 140 }, (_, n) => work(`w${n}`, `d:/p${n % 17}`, n, 1 + (n % 20)));
const away = ({ x, y }) => Math.hypot(x, y);

test("the current work is in the middle, and the longest forgotten at the edge", () => {
  const { dots } = layOut(many);
  const at = (id) => away(dots.find((dot) => dot.thread.id === id));
  assert.equal(at("w0"), 0);
  assert.ok(at("w1") < at("w20") && at("w20") < at("w139"));
  assert.ok(Math.abs(at("w139") - EDGE) < 1e-6);
});

test("every piece of work has its place, and hardly any cover each other", () => {
  const { dots } = layOut(many);
  assert.equal(new Set(dots.map((dot) => dot.thread.id)).size, 140);
  const covering = dots.flatMap((a, n) => dots.slice(n + 1).filter((b) => Math.hypot(a.x - b.x, a.y - b.y) < (a.size + b.size) * 0.6));
  assert.ok(covering.length <= 3, `${covering.length} pairs`);
});

test("the names of projects do not cover each other", () => {
  const { labels } = layOut(many);
  assert.equal(labels.length, 17);
  for (const right of [true, false]) {
    const heights = labels.filter((label) => label.x >= 0 === right).map((label) => label.y).sort((a, b) => a - b);
    heights.slice(1).forEach((y, n) => assert.ok(y - heights[n] >= 18.9));
  }
});

test("the same work is always drawn in the same place", () => {
  assert.deepEqual(layOut(many), layOut(many));
});

test("little or no work can be drawn too", () => {
  assert.deepEqual(layOut([]), { dots: [], labels: [], rings: [] });
  assert.equal(layOut([work("a", "d:/p", 0)]).dots.length, 1);
});
