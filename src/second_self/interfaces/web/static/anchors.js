/**
 * Remember where the island of each project is, so that you find it in the same place tomorrow.
 * A wide window and a narrow one need other places, so each size has its own.
 */

/** @typedef {import("./islands.js").Anchors} Anchors */
/** @typedef {{ last: string, sizes: Record<string, Record<string, { x: number, y: number }>> }} Kept */

const KEPT = "islands";

/** @param {number} width @param {number} height about this size: a few pixels more change nothing */
const size = (width, height) => `${Math.round(width / 200)} by ${Math.round(height / 150)}`;

/** @returns {Kept} */
const read = () => JSON.parse(localStorage.getItem(KEPT) ?? '{"last":"","sizes":{}}');

/** The places for this size, or else those you saw last. @param {number} width @param {number} height @returns {Anchors} */
export function readAnchors(width, height) {
  const { last, sizes } = read();
  return new Map(Object.entries(sizes[size(width, height)] ?? sizes[last] ?? {}));
}

/** @param {number} width @param {number} height @param {Anchors} anchors */
export function keepAnchors(width, height, anchors) {
  const last = size(width, height);
  localStorage.setItem(KEPT, JSON.stringify({ last, sizes: { ...read().sizes, [last]: Object.fromEntries(anchors) } }));
}
