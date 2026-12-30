/**
 * Where does each piece of work belong on the map?
 *
 * The middle is what you are on now. The more messages went to other work since, the
 * further out it is. Each project has its own direction. Nothing here draws anything.
 */

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {{ thread: ThreadSummary, x: number, y: number, size: number }} Dot */
/** @typedef {{ project: string, count: number, x: number, y: number, side: "start" | "middle" | "end" }} Label */
/** @typedef {{ messages: number, radius: number }} Ring */

export const EDGE = 270; // the distance of the longest forgotten work
const NEAR = 40; // the distance of what you did just before
const GAP = 0.16; // radians at the top without work, where the rings are named
const LINE = 19; // the least height between two names

/** @param {ThreadSummary[]} threads @returns {{ dots: Dot[], labels: Label[], rings: Ring[] }} */
export function layOut(threads) {
  const longest = Math.max(1, ...threads.map((thread) => thread.quiet_for));
  const distance = (/** @type {number} */ quiet) => (quiet === 0 ? 0 : NEAR + (EDGE - NEAR) * (Math.log1p(quiet) / Math.log1p(longest)));
  const groups = arrange(byProject(threads));
  const width = (/** @type {ThreadSummary[]} */ group) => Math.sqrt(group.length) + 0.6;
  const total = groups.reduce((sum, group) => sum + width(group), 0);
  /** @type {Dot[]} */
  const dots = [];
  /** @type {Label[]} */
  const labels = [];
  let from = -Math.PI / 2 + GAP / 2;
  for (const group of groups) {
    const span = ((2 * Math.PI - GAP) * width(group)) / total;
    const biggestFirst = [...group].sort((a, b) => b.messages - a.messages || a.id.localeCompare(b.id));
    for (const thread of biggestFirst) dots.push(place(thread, distance(thread.quiet_for), from, span, dots));
    const middle = from + span / 2;
    const across = Math.cos(middle);
    labels.push({
      project: group[0]?.project ?? "",
      count: group.length,
      x: (EDGE + 22) * across,
      y: (EDGE + 22) * Math.sin(middle) + 4,
      side: Math.abs(across) < 0.2 ? "middle" : across > 0 ? "start" : "end",
    });
    from += span;
  }
  for (const right of [true, false]) spread(labels.filter((label) => label.x >= 0 === right));
  const rings = [10, 50, 200, 1000, 5000].filter((messages) => messages < longest * 0.8);
  return { dots, labels, rings: rings.map((messages) => ({ messages, radius: distance(messages) })) };
}

/** @param {ThreadSummary[]} threads @returns {ThreadSummary[][]} biggest first */
function byProject(threads) {
  /** @type {Map<string, ThreadSummary[]>} */
  const groups = new Map();
  for (const thread of threads) groups.set(thread.project, [...(groups.get(thread.project) ?? []), thread]);
  return [...groups.values()].sort((a, b) => b.length - a.length || (a[0]?.project ?? "").localeCompare(b[0]?.project ?? ""));
}

/**
 * Names are wide and low, so many fit beside the map but few above and below it. The big
 * projects therefore go to the top and the bottom, and the small ones to the sides.
 * @template Group @param {Group[]} biggestFirst @returns {Group[]}
 */
function arrange(biggestFirst) {
  const [first, second, third, fourth, ...small] = biggestFirst;
  const right = small.filter((_, n) => n % 2 === 0);
  const left = small.filter((_, n) => n % 2 === 1);
  return [first, ...right, third, fourth, ...left, second].filter((group) => group !== undefined);
}

/**
 * The distance is fixed, so only the direction can give way when dots would overlap.
 * @param {ThreadSummary} thread @param {number} distance @param {number} from @param {number} span @param {Dot[]} placed
 * @returns {Dot}
 */
function place(thread, distance, from, span, placed) {
  const size = 3 + 1.7 * Math.sqrt(thread.messages);
  const margin = Math.min(span / 2, (size + 2) / Math.max(distance, 1));
  /** @type {Dot} */
  let best = { thread, x: 0, y: 0, size };
  let least = Infinity;
  for (let n = 0; n < 40 && least > 0; n++) {
    const share = (0.5 + n * 0.618034) % 1; // spreads the tries evenly, and is the same every time
    const angle = from + margin + (span - 2 * margin) * share;
    const [x, y] = [distance * Math.cos(angle), distance * Math.sin(angle)];
    const overlap = placed.reduce((sum, dot) => sum + Math.max(0, dot.size + size + 2 - Math.hypot(dot.x - x, dot.y - y)), 0);
    if (overlap < least) [best, least] = [{ thread, x, y, size }, overlap];
  }
  return best;
}

/** Keep names on one side from covering each other. @param {Label[]} labels */
function spread(labels) {
  const downwards = [...labels].sort((a, b) => a.y - b.y);
  downwards.forEach((label, n) => {
    const above = downwards[n - 1];
    if (above && label.y < above.y + LINE) label.y = above.y + LINE;
  });
}
