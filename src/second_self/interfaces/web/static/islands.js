/**
 * Where does each piece of work belong when you see all of it?
 *
 * Every project is an island. In it, work that used the same files is close together.
 * Nothing here draws anything.
 */

import { projectName } from "./dom.js";

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").WorkTie} WorkTie */
/** @typedef {{ x: number, y: number, r: number }} Place */
/** @typedef {{ project: string, x: number, y: number, ids: string[] }} Island the middle of its name, and what is on it */
/** @typedef {{ x: number, y: number, w: number, h: number }} Box */
/** @typedef {{ w: number, h: number, middle: number }} Outline the room an island needs, and how far from the left of it the middle of the island is */
/** @typedef {Map<string, { x: number, y: number }>} Anchors where the middle of each island belongs, as a share of the width and height */
/** @typedef {{ id: string, x: number, y: number, r: number, vx: number, vy: number }} Body */
/** @typedef {{ project: string, bodies: Body[], width: number, height: number }} Shape */

export const SHORE = 17; // from the outermost dot to the edge of its island
const NAME = 26; // the height of the tab above it, with its name
const LETTER = 7.6; // about how wide a letter of that name is
const EDGE = 11; // of the tab, on both sides of the name
const LOCK = 27; // beside the tab, only on the right
const TURNS = 420;
const LARGEST = 1.9; // how far the dots of an island are moved apart, if there is room: that is room for names
const SMALLEST = 0.4;
const GRID = 10;
const STAYS = 40; // moved less than this, an island is still where you left it
const STEP = 0.1;
const WORTH = 0.78; // islands move only if they cannot be this share as far apart as they could be
const SIDE = 14; // an island stays this far from the left and the right, as the map goes to the very edge of its sheet
const GIVE = 4; // an island that grew a little may come this much closer to the next, before it has to move

/** @param {{ messages: number }} thread */
export const sizeOf = (thread) => 3.6 + 1.7 * Math.sqrt(Math.min(thread.messages, 40));

/**
 * Islands stay where they are known to be. Only if everything could be much further apart
 * otherwise, all of them get a new place.
 * @param {ThreadSummary[]} threads @param {WorkTie[]} ties @param {number} width @param {number} height @param {Anchors} [known]
 * @returns {{ places: Map<string, Place>, islands: Island[], anchors: Anchors }}
 */
export function layOut(threads, ties, width, height, known = new Map()) {
  const shapes = biggestFirst(threads).map((group) => shape(group, ties));
  const best = largest(shapes, width, height);
  // Those that have a place come first, so that a new island never takes it from them.
  const order = [...shapes.filter(({ project }) => known.has(project)), ...shapes.filter(({ project }) => !known.has(project))];
  const wishes = order.map(({ project }) => {
    const anchor = known.get(project);
    return anchor && { x: anchor.x * width, y: anchor.y * height };
  });
  const least = Math.max(SMALLEST, best.apart * WORTH);
  for (let apart = best.apart; known.size && apart >= least; apart -= STEP) {
    const boxes = settle(order.map((one) => outline(one, apart)), wishes, width, height, false);
    if (boxes?.every((box, n) => near(box, wishes[n]))) return drawnTogether(order, boxes, apart, width, height, known);
  }
  return drawnTogether(shapes, centred(best.boxes, width, height), best.apart, width, height, new Map());
}

/** Move everything as far apart as there is room for. @param {Shape[]} shapes @param {number} width @param {number} height */
function largest(shapes, width, height) {
  for (let apart = LARGEST; ; apart -= STEP) {
    const last = apart <= SMALLEST;
    const outlines = shapes.map((one) => outline(one, apart));
    if (!last && outlines.reduce((sum, { w, h }) => sum + w * h, 0) > width * height) continue; // no need to try
    const boxes = settle(outlines, [], width, height, false);
    if (boxes) return { boxes, apart };
    // From a corner more of them fit than around the middle. Only if that is not enough either, they cover each other.
    if (last) return { boxes: settle(outlines, outlines.map(() => ({ x: 0, y: 0 })), width, height, false) ?? settle(outlines, [], width, height, true) ?? [], apart };
  }
}

/**
 * A project keeps its turn while it grows a little, so that the islands do not change places
 * with every new piece of work.
 * @param {ThreadSummary[]} threads @returns {ThreadSummary[][]}
 */
function biggestFirst(threads) {
  /** @type {Map<string, ThreadSummary[]>} */
  const groups = new Map();
  for (const thread of threads) groups.set(thread.project, [...(groups.get(thread.project) ?? []), thread]);
  const rank = (/** @type {ThreadSummary[]} */ group) => Math.round(2 * Math.log2(group.length));
  return [...groups].sort(([a, one], [b, other]) => rank(other) - rank(one) || a.localeCompare(b)).map(([, group]) => group);
}

/** Let ties pull and dots push until they rest. @param {ThreadSummary[]} group @param {WorkTie[]} ties @returns {Shape} */
function shape(group, ties) {
  const wide = 24 * Math.sqrt(group.length);
  const bodies = group.map((thread) => {
    // Everything starts where its id says, so that one more piece of work hardly moves the others.
    const [turn, away] = [chance(thread.id) * 2 * Math.PI, wide * Math.sqrt(chance(`${thread.id}.`))];
    return { id: thread.id, r: sizeOf(thread), x: away * Math.cos(turn), y: away * Math.sin(turn), vx: 0, vy: 0 };
  }).sort((a, b) => a.id.localeCompare(b.id));
  const known = new Map(bodies.map((body) => [body.id, body]));
  const pairs = ties.flatMap(({ one, other }) => {
    const [a, b] = [known.get(one), known.get(other)];
    return a && b ? [{ a, b }] : [];
  });
  for (let turn = 0; turn < TURNS; turn++) {
    bodies.forEach((a, n) => {
      for (const b of bodies.slice(n + 1)) {
        const [dx, dy] = [a.x - b.x || 0.1, a.y - b.y || 0.1];
        const far = Math.hypot(dx, dy);
        const need = a.r + b.r + 15;
        move(a, b, dx / far, dy / far, 380 / (far * far) + Math.max(0, need - far) * 0.3);
      }
    });
    for (const { a, b } of pairs) {
      const [dx, dy] = [a.x - b.x, a.y - b.y];
      const far = Math.hypot(dx, dy) || 1;
      move(a, b, dx / far, dy / far, (40 - far) * 0.022);
    }
    const speed = 1 - turn / TURNS;
    for (const body of bodies) {
      body.x += (body.vx - body.x * 0.013) * speed;
      body.y += (body.vy - body.y * 0.019) * speed; // a little wider than high, like the page
      body.vx = (body.vx - body.x * 0.013) * 0.6;
      body.vy = (body.vy - body.y * 0.019) * 0.6;
    }
  }
  const [left, right] = [Math.min(...bodies.map(({ x, r }) => x - r)), Math.max(...bodies.map(({ x, r }) => x + r))];
  const [top, bottom] = [Math.min(...bodies.map(({ y, r }) => y - r)), Math.max(...bodies.map(({ y, r }) => y + r))];
  for (const body of bodies) (body.x -= (left + right) / 2), (body.y -= (top + bottom) / 2);
  return { project: group[0]?.project ?? "", bodies, width: right - left, height: bottom - top };
}

/** @param {Body} a @param {Body} b @param {number} x @param {number} y @param {number} push below 0 it pulls */
function move(a, b, x, y, push) {
  a.vx += x * push;
  a.vy += y * push;
  b.vx -= x * push;
  b.vy -= y * push;
}

/** The room an island takes, with its name and its lock. @param {Shape} one @param {number} apart @returns {Outline} */
function outline({ project, width, height }, apart) {
  const [ground, tab] = [(width * apart) / 2 + SHORE, (projectName(project).length * LETTER) / 2 + EDGE];
  const middle = Math.max(ground, tab);
  return { w: middle + Math.max(ground, tab + LOCK), h: height * apart + 2 * SHORE + NAME, middle };
}

/**
 * Give each island the free spot nearest to where it belongs, or to the middle if it is new.
 * @param {Outline[]} boxes @param {({ x: number, y: number } | undefined)[]} wishes @param {number} width @param {number} height @param {boolean} anyway even if they cover each other
 * @returns {(Box & Outline)[] | null}
 */
function settle(boxes, wishes, width, height, anyway) {
  /** @type {(Box & Outline)[]} */
  const placed = [];
  for (const [n, { w, h, middle }] of boxes.entries()) {
    /** @type {(Box & Outline) | null} */
    let best = null;
    let least = Infinity;
    const wish = wishes[n];
    // The first one of all goes to the left, which leaves the second one room beside it.
    const to = wish ?? { x: placed.length ? width / 2 : width * 0.36, y: height / 2 };
    const free = (/** @type {number} */ x, /** @type {number} */ y, near = 0) =>
      placed.every((other) => Math.max(x - other.x - other.w, other.x - x - w) > 10 - near || Math.max(y - other.y - other.h, other.y - y - h) > 7 - near);
    const [left, top] = [to.x - middle, to.y - h / 2];
    if (wish && left >= SIDE && top >= 0 && left + w <= width - SIDE && top + h <= height && free(left, top, GIVE)) {
      placed.push({ x: left, y: top, w, h, middle });
      continue;
    }
    for (let x = SIDE; x <= width - w - SIDE; x += GRID) {
      for (let y = 2; y <= height - h - 2; y += GRID) {
        const away = Math.hypot((x - left) / width, (y - top) / height);
        if (away < least && free(x, y)) {
          [best, least] = [{ x, y, w, h, middle }, away];
        }
      }
    }
    if (!best && !anyway) return null;
    placed.push(best ?? { x: Math.max(SIDE, (width - w) / 2), y: Math.max(2, height - h - 2), w, h, middle });
  }
  return placed;
}

/** @param {Box & Outline} box @param {{ x: number, y: number } | undefined} wish */
function near({ x, y, h, middle }, wish) {
  return !wish || Math.hypot(x + middle - wish.x, y + h / 2 - wish.y) < STAYS;
}

/** @param {(Box & Outline)[]} boxes @param {number} width @param {number} height */
function centred(boxes, width, height) {
  const across = (width - Math.min(...boxes.map(({ x }) => x)) - Math.max(...boxes.map(({ x, w }) => x + w))) / 2;
  const down = (height - Math.min(...boxes.map(({ y }) => y)) - Math.max(...boxes.map(({ y, h }) => y + h))) / 2;
  return boxes.map((box) => ({ ...box, x: box.x + across, y: box.y + down }));
}

/** @param {Shape[]} shapes @param {(Box & Outline)[]} boxes @param {number} apart @param {number} width @param {number} height @param {Anchors} known what has a place keeps it */
function drawnTogether(shapes, boxes, apart, width, height, known) {
  const small = Math.min(1, Math.max(0.6, apart));
  const anchors = new Map(known);
  /** @type {Map<string, Place>} */
  const places = new Map();
  const islands = shapes.flatMap(({ project, bodies, height: high }, n) => {
    const box = boxes[n];
    if (!box) return [];
    const [x, y] = [box.x + box.middle, box.y + (box.h + NAME) / 2];
    if (!known.has(project)) anchors.set(project, { x: x / width, y: (box.y + box.h / 2) / height });
    for (const body of bodies) places.set(body.id, { x: x + body.x * apart, y: y + body.y * apart, r: body.r * small });
    return [{ project, x, y: y - (high * apart) / 2 - SHORE - 6, ids: bodies.map(({ id }) => id) }];
  });
  return { places, islands, anchors };
}

/** The line around an island: its outermost dots. @param {Place[]} places @returns {Place[]} */
export function shore(places) {
  const sorted = [...places].sort((a, b) => a.x - b.x || a.y - b.y);
  return [...half(sorted), ...half(sorted.reverse())];
}

/** @param {Place[]} places from one end to the other */
function half(places) {
  /** @type {Place[]} */
  const line = [];
  for (const place of places) {
    for (let [a, b] = line.slice(-2); a && b && (b.x - a.x) * (place.y - a.y) <= (b.y - a.y) * (place.x - a.x); [a, b] = line.slice(-2)) line.pop();
    line.push(place);
  }
  return line;
}

/** Always the same number from 0 to 1 for the same text. @param {string} text */
function chance(text) {
  let hash = 2166136261;
  for (const letter of text) hash = Math.imul(hash ^ (letter.codePointAt(0) ?? 0), 16777619);
  return ((hash ^ (hash >>> 15)) >>> 0) / 4294967296;
}
