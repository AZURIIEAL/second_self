/**
 * Remember where the island of each project is, so that you find it in the same place tomorrow.
 * A wide window and a narrow one need other places, so each size has its own.
 */

/** @typedef {import("./islands.js").Anchors} Anchors */
/** @typedef {import("./whose.js").Whose} Whose */
/** @typedef {{ last: string, sizes: Record<string, Record<string, { x: number, y: number }>> }} Kept */

const KEPT = "islands";

/** @param {number} width @param {number} height about this size: a few pixels more change nothing */
const size = (width, height) => `${Math.round(width / 200)} by ${Math.round(height / 150)}`;

/** @param {Whose} whose @returns {Kept} */
const read = ({ kept }) => JSON.parse(localStorage.getItem(kept + KEPT) ?? '{"last":"","sizes":{}}');

/** The places for this size, or else those you saw last. @param {number} width @param {number} height @param {Whose} whose @returns {Anchors} */
export function readAnchors(width, height, whose) {
  const { last, sizes } = read(whose);
  return new Map(Object.entries(sizes[size(width, height)] ?? sizes[last] ?? {}));
}

/** @param {number} width @param {number} height @param {Anchors} anchors @param {Whose} whose */
export function keepAnchors(width, height, anchors, whose) {
  const last = size(width, height);
  localStorage.setItem(whose.kept + KEPT, JSON.stringify({ last, sizes: { ...read(whose).sizes, [last]: Object.fromEntries(anchors) } }));
}
