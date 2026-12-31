/** The line around an island: smooth, and through its outermost dots. */

import { shore } from "./islands.js";

/** @typedef {{ x: number, y: number }} Point */
/** @typedef {import("./islands.js").Place} Place */

/** What to draw around these dots. It goes through the outermost ones, so its stroke has to be wide enough to cover them. @param {Place[]} places */
export function coast(places) {
  const line = [...new Set(shore(places))]; // where its two halves meet, a dot is in both
  const [first] = line;
  if (!first) return "";
  if (line.length < 3) return `M${line.map(at).join("L")}Z`;
  const point = (/** @type {number} */ n) => line[(n + line.length) % line.length] ?? first;
  return `M${at(first)}${line.map((here, n) => bend(point(n - 1), here, point(n + 1), point(n + 2))).join("")}Z`;
}

/** Is this on the island? @param {Place[]} line around it, from `shore` @param {Point} point @param {number} wide how far the land goes beyond that line */
export function isOnLand(line, { x, y }, wide) {
  const sides = line.map((a, n) => ({ a, b: line[(n + 1) % line.length] ?? a }));
  const inside = sides.length > 2 && sides.every(({ a, b }) => (b.x - a.x) * (y - a.y) - (b.y - a.y) * (x - a.x) >= 0);
  return inside || sides.some(({ a, b }) => {
    const long = (b.x - a.x) ** 2 + (b.y - a.y) ** 2;
    const share = long && Math.min(1, Math.max(0, ((x - a.x) * (b.x - a.x) + (y - a.y) * (b.y - a.y)) / long));
    return Math.hypot(a.x + (b.x - a.x) * share - x, a.y + (b.y - a.y) * share - y) < wide;
  });
}

/** @param {Point} point */
const at = ({ x, y }) => `${x.toFixed(1)} ${y.toFixed(1)}`;

/** A curve from `a` to `b` that goes on smoothly from the one before, without loops (Catmull and Rom, centripetal). @param {Point} before @param {Point} a @param {Point} b @param {Point} after */
function bend(before, a, b, after) {
  const [first, middle, last] = [[before, a], [a, b], [b, after]].map(([p, q]) => Math.sqrt(Math.hypot((p?.x ?? 0) - (q?.x ?? 0), (p?.y ?? 0) - (q?.y ?? 0))) || 1);
  const pull = (/** @type {Point} */ from, /** @type {Point} */ here, /** @type {Point} */ to, side = 1) => {
    const share = (/** @type {"x" | "y"} */ name) => (side ** 2 * to[name] - (middle ?? 1) ** 2 * from[name] + (2 * side ** 2 + 3 * side * (middle ?? 1) + (middle ?? 1) ** 2) * here[name]) / (3 * side * (side + (middle ?? 1)));
    return { x: share("x"), y: share("y") };
  };
  return `C${at(pull(before, a, b, first))} ${at(pull(after, b, a, last))} ${at(b)}`;
}
