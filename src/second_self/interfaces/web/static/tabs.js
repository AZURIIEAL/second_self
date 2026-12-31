/** Where the name of each project stands: outside the circles, in the direction of its work. Nothing here draws anything. */

import { seen } from "./camera.js";
import { isIn } from "./circles.js";
import { projectName } from "./dom.js";
import { cover, shortened } from "./labels.js";
import { HEADING, TAB, tabBox } from "./marks.js";

/** @typedef {import("./camera.js").Camera} Camera */
/** @typedef {import("./camera.js").Point} Point */
/** @typedef {import("./circles.js").Box} Box */
/** @typedef {import("./circles.js").Layout} Layout */
/** @typedef {import("./circles.js").Place} Place */
/** @typedef {import("./circles.js").Slice} Slice */
/** @typedef {import("./marks.js").Tab} Tab */

const AWAY = 12; // from the outermost circle to a name
const PAGE = { side: 8, top: 22, bottom: 12 }; // a name stays this far on the page
const BESIDE = 6; // the least from the middle to a name above or below the circles
const LONGEST = 250;
const LEAST = 88; // with less room than this a name says nothing, so it is left out until you come closer
const STEP = 5;
const STEPS = { whole: 24, all: 44 }; // how often a name may look for a better place: first where it is not cut. Further away nobody would know what it belongs to
const LINE = TAB.high + 4; // from one name to the next

/**
 * When you are so close that the edge is out of sight, a name stands where its slice leaves the page.
 * @param {Layout} layout @param {Camera} camera @param {Map<string, Place>} places where work is on the page
 * @param {{ width: number, height: number, lens: Box }} page @param {(project: string, at: boolean) => boolean} open is the way to its memories there?
 * @returns {Tab[]}
 */
export function tabsOf({ slices, middle, edge }, camera, places, { width, height, lens }, open) {
  const from = seen(camera, { ...middle, r: 0 });
  const far = edge * camera.close + AWAY;
  const at = sliceAt({ slices, middle, edge }, camera, { width, height });
  const lines = camera.close === 1 && width / 2 - edge - AWAY - PAGE.side > LEAST ? linesOf(slices, from, far, height) : new Map();
  /** @type {Box[]} */
  const taken = [lens];
  return [...slices].sort((a, b) => Number(b === at) - Number(a === at) || b.ids.length - a.ids.length).flatMap((slice) => {
    const here = slice.ids.flatMap((id) => places.get(id) ?? []).filter(({ x, y }) => x > 0 && y > 0 && x < width && y < height);
    if (here.length === 0) return [];
    const mean = { x: here.reduce((sum, { x }) => sum + x, 0) / here.length, y: here.reduce((sum, { y }) => sum + y, 0) / here.length };
    const straight = slice.from + slice.span / 2;
    const end = leaves(from, straight, far, width, height) ?? leaves(from, Math.atan2(mean.y - from.y, mean.x - from.x), far, width, height);
    if (!end) return [];
    const left = end.x < from.x;
    const isOpen = open(slice.project, slice === at);
    const name = shortened(projectName(slice.project), LONGEST, HEADING.size, HEADING.weight);
    const steps = Array.from({ length: camera.close > 1 ? 2 * Math.ceil(height / STEP) : STEPS.all }, (_, n) => STEP * (n % 2 ? (n + 1) / 2 : -n / 2));
    for (const [n, step] of [...steps.slice(0, STEPS.whole), ...steps].entries()) {
      const y = (lines.get(slice) ?? end.y + 4) + step;
      if (y < PAGE.top || y > height - PAGE.bottom) continue;
      const near = end.out ? from.x + (left ? -1 : 1) * besideAt(y - from.y, far) : end.x;
      const free = (left ? near : width - near) - PAGE.side;
      const long = tabBox({ said: name, x: 0, y, left, open: isOpen }).w;
      // From afar no name covers work. Once you are close it may, because then you can move the map.
      if (camera.close === 1 && free < (n < STEPS.whole ? long : LEAST)) continue;
      const said = camera.close > 1 || free >= long ? name : shortened(name, free - tabBox({ said: "", x: 0, y, left, open: isOpen }).w, HEADING.size, HEADING.weight);
      const box = tabBox({ said, x: 0, y, left, open: isOpen });
      const x = Math.max(PAGE.side, Math.min(width - PAGE.side - box.w, left ? near - box.w : near));
      const tab = { project: slice.project, said, x: x - box.x, y, left, open: isOpen };
      const wide = { ...box, x: x - 3, y: box.y - 2, w: box.w + 6, h: box.h + 4 };
      if (taken.some((other) => cover(other, wide))) continue;
      taken.push(tabBox(tab));
      return [tab];
    }
    return [];
  });
}

/**
 * When there is room beside the circles for all names, those that would cover each other move apart, each as little as
 * it can. They stay in the order of their slices. @param {Slice[]} slices @param {Point} from @param {number} far @param {number} height
 */
function linesOf(slices, from, far, height) {
  /** @type {Map<Slice, number>} */
  const lines = new Map();
  for (const isLeft of [true, false]) {
    const side = slices.map((slice) => ({ slice, turn: slice.from + slice.span / 2 })).filter(({ turn }) => Math.cos(turn) < 0 === isLeft)
      .map(({ slice, turn }) => ({ slice, y: from.y + far * Math.sin(turn) + 4 })).sort((a, b) => a.y - b.y);
    /** Names that touch move as one. @type {{ sum: number, count: number }[]} */
    const groups = [];
    side.forEach(({ y }, n) => {
      let last = { sum: y - n * LINE, count: 1 };
      for (let before = groups.at(-1); before && before.sum / before.count > last.sum / last.count; before = groups.at(-1)) {
        last = { sum: before.sum + last.sum, count: before.count + last.count };
        groups.pop();
      }
      groups.push(last);
    });
    const starts = groups.flatMap(({ sum, count }) => Array.from({ length: count }, () => sum / count));
    side.forEach(({ slice }, n) => lines.set(slice, Math.max(PAGE.top, Math.min(height - PAGE.bottom - (side.length - 1) * LINE, starts[n] ?? 0)) + n * LINE));
  }
  return lines;
}

/** In which slice is the middle of the page? @param {Pick<Layout, "slices" | "middle" | "edge">} layout @param {Camera} camera @param {{ width: number, height: number }} page */
export function sliceAt({ slices, middle, edge }, camera, { width, height }) {
  const from = seen(camera, { ...middle, r: 0 });
  const [x, y] = [width / 2 - from.x, height / 2 - from.y];
  return camera.close > 1 && Math.hypot(x, y) < edge * camera.close ? slices.find((slice) => isIn(slice, Math.atan2(y, x))) : undefined;
}

/** How far beside the middle a name starts at this height, so that it is just outside the circles. @param {number} y from the middle to its line @param {number} far */
function besideAt(y, far) {
  const [top, bottom] = [y - TAB.above, y - TAB.above + TAB.high];
  const closest = top > 0 ? top : bottom < 0 ? bottom : 0;
  return Math.max(BESIDE, Math.sqrt(Math.max(0, far ** 2 - closest ** 2)));
}

/** The last point on the page in this direction, or the edge of the circles if that comes first. @param {Point} from @param {number} turn @param {number} far @param {number} width @param {number} height */
function leaves(from, turn, far, width, height) {
  const [across, down] = [Math.cos(turn), Math.sin(turn)];
  let [first, last] = [0, far];
  for (const [start, by, low, high] of /** @type {const} */ ([[from.x, across, PAGE.side, width - PAGE.side], [from.y, down, PAGE.top, height - PAGE.bottom]])) {
    const [a, b] = [(low - start) / (by || 1e-9), (high - start) / (by || 1e-9)];
    [first, last] = [Math.max(first, Math.min(a, b)), Math.min(last, Math.max(a, b))];
  }
  return first <= last ? { x: from.x + across * last, y: from.y + down * last, out: last === far } : null;
}

