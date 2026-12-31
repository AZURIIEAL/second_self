/**
 * Where does everything belong when you stand in front of one piece of work, or of one file?
 *
 * It is in the middle. Around it is what belongs to it, and behind that what belongs to
 * those. Nothing here draws anything.
 */

import { sizeOf } from "./circles.js";

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").WorkTie} WorkTie */
/** @typedef {import("./ties.js").Ties} Ties */
/** @typedef {{ x: number, y: number, r: number, step: 0 | 1 | 2, turn: number }} Spot `step`: how many ties away; `turn`: in which direction */
/** @typedef {{ one: string, other: string, tie: WorkTie, step: 1 | 2 }} Line */
/** @typedef {{ places: Map<string, Spot>, lines: Line[], left: number }} Surroundings `left`: how many there was no room for */

export const NARROW = 620; // below this there is only room for what is right around it
const TOP = -Math.PI / 2;
const OWN = 1.25; // the share of the circle a neighbour takes, even with nothing behind it

/**
 * @param {string} id @param {Map<string, ThreadSummary>} threads @param {Ties} ties @param {number} width @param {number} height
 * @returns {Surroundings}
 */
export function aroundWork(id, threads, ties, width, height) {
  const narrow = width < NARROW;
  const [most, behind] = narrow ? [6, 0] : [9, 3];
  const neighbours = ties.of(id);
  const seen = new Set([id, ...neighbours.slice(0, most).map((one) => one.id)]);
  const branches = neighbours.slice(0, most).map((one) => {
    const next = ties.of(one.id).filter((other) => !seen.has(other.id)).slice(0, behind);
    for (const other of next) seen.add(other.id);
    return { ...one, next };
  });
  const whole = branches.reduce((sum, { next }) => sum + OWN + next.length, 0);
  const share = (/** @type {number} */ behindIt) => (2 * Math.PI * (OWN + behindIt)) / whole;
  const place = placer(threads, width, height);
  /** @type {Surroundings} */
  const found = { places: new Map(), lines: [], left: neighbours.length - branches.length };
  found.places.set(id, { x: width / 2, y: height / 2, r: radius(threads, id) + 5, step: 0, turn: 0 });
  let from = TOP - share(branches[0]?.next.length ?? 0) / 2; // the closest one is at the top
  for (const { id: near, tie, next } of branches) {
    const span = share(next.length);
    found.places.set(near, place(near, from + span / 2, narrow ? [0.33, 0.34] : [0.225, 0.25], 1));
    found.lines.push({ one: id, other: near, tie, step: 1 });
    next.forEach((other, n) => {
      found.places.set(other.id, place(other.id, from + (span * (n + 0.5)) / next.length, [0.345, 0.43], 2));
      found.lines.push({ one: near, other: other.id, tie: other.tie, step: 2 });
    });
    from += span;
  }
  return found;
}

/**
 * All work that used one file: the closest to now first, clockwise from the top.
 * @param {string[]} users @param {Map<string, ThreadSummary>} threads @param {number} width @param {number} height
 * @returns {Surroundings}
 */
export function aroundFile(users, threads, width, height) {
  const narrow = width < NARROW;
  const quiet = (/** @type {string} */ id) => threads.get(id)?.quiet_for ?? Infinity;
  const order = users.filter((id) => threads.has(id)).sort((a, b) => quiet(a) - quiet(b));
  const one = order.length <= (narrow ? 7 : 11); // they fit in one circle
  const inner = one ? order.length : narrow ? 6 : Math.min(9, Math.ceil(order.length * 0.38));
  const shown = order.slice(0, inner + (one || narrow ? 0 : 18));
  const place = placer(threads, width, height);
  /** @type {Map<string, Spot>} */
  const places = new Map();
  shown.forEach((id, n) => {
    const near = n < inner;
    const turn = near ? n / inner : (n - inner + 0.5) / (shown.length - inner);
    places.set(id, place(id, TOP + turn * 2 * Math.PI, !near ? [0.335, 0.43] : narrow ? [0.33, 0.34] : one ? [0.25, 0.3] : [0.19, 0.22], near ? 1 : 2));
  });
  return { places, lines: [], left: order.length - shown.length };
}

/** @param {Map<string, ThreadSummary>} threads @param {string} id */
function radius(threads, id) {
  const thread = threads.get(id);
  return thread ? sizeOf(thread) : 4;
}

/** @param {Map<string, ThreadSummary>} threads @param {number} width @param {number} height */
function placer(threads, width, height) {
  /** @param {string} id @param {number} turn @param {[number, number]} away as a share of the width and height @param {1 | 2} step @returns {Spot} */
  return (id, turn, [across, down], step) => ({
    x: width / 2 + across * width * Math.cos(turn),
    y: height / 2 + down * height * Math.sin(turn),
    r: radius(threads, id) + (step === 1 ? 1.5 : 0),
    step,
    turn,
  });
}
