/**
 * Where does each piece of work belong on the map?
 *
 * The middle is what you are on now. The more messages went to other work since, the further out it is. Each project
 * has a slice of the circle, and so its own direction. Nothing here draws anything.
 */

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {{ x: number, y: number, r: number }} Place */
/** @typedef {{ x: number, y: number, w: number, h: number }} Box */
/** @typedef {{ project: string, ids: string[], from: number, span: number }} Slice `from` and `span`: in radians, clockwise */
/** @typedef {{ messages: number, r: number }} Circle everything on it is this many messages ago */
/** @typedef {{ places: Map<string, Place>, slices: Slice[], circles: Circle[], middle: { x: number, y: number }, edge: number }} Layout */
/** @typedef {{ id: string, r: number, away: number, slice: Slice, x: number, y: number }} Dot `away`: how far out it belongs; `x` and `y`: from the middle */

const ROOM = { beside: 232, above: 38, least: 8 }; // around the circles, for the names of the projects
const BUTTONS = { narrow: 620, high: 46 }; // on a narrow page they are under the circles, and not beside them
const FULL = 270; // with less room than this, the dots get smaller too
const NEAR = 0.15; // the distance of what you did just before, as a share of the longest
const WIDER = 1.4; // most work is long ago, so the outer circles get more of the room
const BETWEEN = 0.022; // radians that stay free on each side of a slice, so that you see where it ends
const TOP = -Math.PI / 2;
const GAP = 0.16; // radians at the top without work, where the circles say how many messages they are
const COUNTS = [10, 50, 200, 1000, 5000];
const GOLDEN = 0.618034; // spreads the tries evenly, and is the same every time
const TRIES = 30;
const ROUNDS = 80;
const SLACK = 10; // a dot may be this much closer or further than it should, so that it covers no other
const APART = 2.5;

/** @param {ThreadSummary} thread */
export const sizeOf = (thread) => 3.6 + 1.7 * Math.sqrt(Math.min(thread.messages, 40));

/** @param {ThreadSummary[]} threads @param {number} width @param {number} height @returns {Layout} */
export function layOut(threads, width, height) {
  const beside = Math.max(ROOM.least, Math.min(ROOM.beside, (width - 520) * 0.7)); // a narrow page has no room for names there
  const middle = { x: width / 2, y: (height - (width < BUTTONS.narrow ? BUTTONS.high : 0)) / 2 };
  const edge = Math.max(40, Math.min(middle.y - ROOM.above, middle.x - beside));
  const longest = Math.max(1, ...threads.map((thread) => thread.quiet_for));
  const distance = (/** @type {number} */ messages) => edge * (NEAR + (1 - NEAR) * (Math.log1p(messages) / Math.log1p(longest)) ** WIDER);
  const [now] = threads.filter((thread) => thread.quiet_for === 0).sort((a, b) => b.last_at - a.last_at || a.id.localeCompare(b.id));
  const groups = arrange(byProject(threads));
  const wide = (/** @type {ThreadSummary[]} */ group) => Math.sqrt(group.length) + 0.6;
  const total = groups.reduce((sum, group) => sum + wide(group), 0);
  /** @type {Dot[]} */
  const dots = [];
  let from = TOP + GAP / 2;
  const slices = groups.map((group) => {
    const slice = { project: group[0]?.project ?? "", ids: group.map(({ id }) => id), from, span: ((2 * Math.PI - GAP) * wide(group)) / total };
    from += slice.span;
    for (const thread of group) dots.push(place(thread.id, sizeOf(thread) * Math.min(1, edge / FULL), thread === now ? 0 : distance(thread.quiet_for), slice, dots));
    return slice;
  });
  settle(dots);
  return {
    places: new Map(dots.map(({ id, x, y, r }) => [id, { x: middle.x + x, y: middle.y + y, r }])), slices, middle, edge,
    circles: COUNTS.filter((messages) => messages < longest * 0.7).map((messages) => ({ messages, r: distance(messages) })),
  };
}

/** @param {ThreadSummary[]} threads @returns {ThreadSummary[][]} biggest first */
function byProject(threads) {
  /** @type {Map<string, ThreadSummary[]>} */
  const groups = new Map();
  for (const thread of threads) groups.set(thread.project, [...(groups.get(thread.project) ?? []), thread]);
  for (const group of groups.values()) group.sort((a, b) => b.messages - a.messages || a.id.localeCompare(b.id));
  return [...groups.values()].sort((a, b) => b.length - a.length || (a[0]?.project ?? "").localeCompare(b[0]?.project ?? ""));
}

/**
 * Names are wide and low, so many fit beside the circles but few above and below them. The big projects therefore go
 * to the top and the bottom, and the small ones to the sides. @template Group @param {Group[]} biggestFirst @returns {Group[]}
 */
function arrange(biggestFirst) {
  const [first, second, third, fourth, ...small] = biggestFirst;
  const right = small.filter((_, n) => n % 2 === 0);
  const left = small.filter((_, n) => n % 2 === 1);
  return [first, ...right, third, fourth, ...left, second].filter((group) => group !== undefined);
}

/** The direction in its slice where it covers the least. @param {string} id @param {number} r @param {number} away @param {Slice} slice @param {Dot[]} placed @returns {Dot} */
function place(id, r, away, slice, placed) {
  /** @type {Dot} */
  let best = { id, r, away, slice, x: 0, y: 0 };
  let least = Infinity;
  for (let n = 0; n < TRIES && least > 0; n++) {
    const turn = slice.from + slice.span * ((0.5 + n * GOLDEN) % 1);
    const dot = held({ ...best, x: away * Math.cos(turn), y: away * Math.sin(turn) });
    const covers = placed.reduce((sum, other) => sum + Math.max(0, tooClose(dot, other)), 0);
    if (covers < least) [best, least] = [dot, covers];
  }
  return best;
}

/** Dots that still cover each other make room, as far as their slice and their distance let them. @param {Dot[]} dots */
function settle(dots) {
  for (let round = 0, still = false; round < ROUNDS && !still; round++) {
    still = true;
    dots.forEach((a, n) => {
      for (let m = n + 1; m < dots.length; m++) {
        const b = /** @type {Dot} */ (dots[m]);
        const push = tooClose(a, b) / 2;
        if (push <= 0.05) continue;
        still = false;
        const [x, y] = [a.x - b.x || 0.01, a.y - b.y];
        const long = Math.hypot(x, y);
        Object.assign(a, held({ ...a, x: a.x + (x / long) * push, y: a.y + (y / long) * push }));
        Object.assign(b, held({ ...b, x: b.x - (x / long) * push, y: b.y - (y / long) * push }));
      }
    });
  }
}

/** @param {Dot} a @param {Dot} b */
const tooClose = (a, b) => a.r + b.r + APART - Math.hypot(a.x - b.x, a.y - b.y);

/** Where it wants to be, but not out of its slice, and not at another distance. @param {Dot} dot @returns {Dot} */
function held(dot) {
  const { away, r, slice: { from, span } } = dot;
  if (away === 0) return { ...dot, x: 0, y: 0 };
  const far = Math.max(away - SLACK, Math.min(away + SLACK, Math.hypot(dot.x, dot.y)));
  const middle = from + span / 2;
  const free = Math.max(0, span / 2 - BETWEEN - r / far);
  const turn = middle + Math.max(-free, Math.min(free, turned(Math.atan2(dot.y, dot.x) - middle)));
  return { ...dot, x: far * Math.cos(turn), y: far * Math.sin(turn) };
}

/** The same direction, between half a turn back and half a turn on. @param {number} turn */
const turned = (turn) => turn - 2 * Math.PI * Math.round(turn / (2 * Math.PI));

/** @param {Slice} slice @param {number} turn */
export const isIn = ({ from, span }, turn) => Math.abs(turned(turn - from - span / 2)) <= span / 2;
