/** Write names on the map where they cover nothing. Whatever comes first gets the best place. */

import { svg } from "./dom.js";

/** @typedef {import("./circles.js").Box} Box */
/** @typedef {"right" | "left" | "below" | "above" | "above left" | "above right" | "below left" | "below right"} Side */
/** @typedef {{ size: number, weight: number, most: number, sides: Side[], always?: boolean, shorter?: boolean, name?: string }} Style `most`: the greatest width; `always`: even if it covers something; `shorter`: rather cut than left out */
/** @typedef {{ of: string, said: string, x: number, y: number, box: Box, style: Style }} Label `of`: whose name it is; `x` and `y`: from the middle of its dot */

const SHORTER = [1, 0.75, 0.55];
const pen = document.createElement("canvas").getContext("2d");

/** @param {string} text @param {number} size @param {number} weight */
export function widthOf(text, size, weight) {
  if (!pen) return text.length * size * 0.55;
  pen.font = `${weight} ${size}px Figtree, "Segoe UI", sans-serif`;
  return pen.measureText(text).width;
}

/** Names of work are often a whole sentence. @param {string} text @param {number} most @param {number} size @param {number} weight */
export function shortened(text, most, size, weight) {
  if (widthOf(text, size, weight) <= most) return text;
  let [fits, not] = [0, text.length];
  while (not - fits > 1) {
    const middle = Math.floor((fits + not) / 2);
    if (widthOf(`${text.slice(0, middle)}…`, size, weight) <= most) fits = middle;
    else not = middle;
  }
  const cut = text.slice(0, fits);
  const space = cut.lastIndexOf(" ");
  return `${(space > fits * 0.6 ? cut.slice(0, space) : cut).trimEnd()}…`;
}

/** @param {Box} a @param {Box} b */
export const cover = (a, b) => shared(a, b) > 0;

/** How much of one is under the other. @param {Box} a @param {Box} b */
function shared(a, b) {
  const [across, down] = [Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x), Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y)];
  return across > 0 && down > 0 ? across * down : 0;
}

export class Labels {
  /** @param {number} width @param {number} height @param {Box[]} taken where nothing may be written */
  constructor(width, height, taken) {
    this.page = { width, height };
    this.taken = taken;
    /** @type {Label[]} */
    this.written = [];
  }

  /** @param {string} of @param {string} text @param {{ x: number, y: number }} at @param {number} gap from the middle of the dot @param {Style} style */
  write(of, text, at, gap, style) {
    const { size, weight, most, sides, always, shorter } = style;
    // What has to be written is rather cut shorter than put on top of something.
    const tries = (always || shorter ? SHORTER : [1]).map((share) => this.spotsFor(shortened(text, most * share, size, weight), at, gap, size, weight, sides));
    const best = tries.flat().sort((a, b) => a.hides - b.hides)[0];
    if (!best || (best.hides > 0 && !always)) return;
    this.taken.push(best.box);
    this.written.push({ of, said: best.said, x: best.x - at.x, y: best.y - at.y, box: best.box, style });
  }

  /** @param {string} said @param {{ x: number, y: number }} at @param {number} gap @param {number} size @param {number} weight @param {Side[]} sides */
  spotsFor(said, at, gap, size, weight, sides) {
    const w = widthOf(said, size, weight);
    const [before, after] = [at.x - w, at.x];
    const [middle, over, under] = [at.y + size * 0.35, at.y - gap - 2, at.y + gap + size * 0.8];
    const spots = {
      right: [after + gap, middle], left: [before - gap, middle], below: [at.x - w / 2, under], above: [at.x - w / 2, over],
      "above left": [before, over], "above right": [after, over], "below left": [before, under], "below right": [after, under],
    };
    return sides.flatMap((side) => {
      const [x = 0, y = 0] = spots[side];
      const box = { x: x - 3, y: y - size, w: w + 6, h: size * 1.35 };
      const fits = x > 2 && x + w < this.page.width - 2 && y > size && y < this.page.height - 2;
      return fits ? [{ said, x, y, box, hides: this.taken.reduce((sum, other) => sum + shared(box, other), 0) }] : [];
    });
  }
}

/** @param {Label} label @param {{ x: number, y: number }} at its dot @param {string} [more] what else is true of it */
export function labelMark({ said, x, y, style: { size, weight, name = "" } }, at, more = "") {
  return svg("text", { x: at.x + x, y: at.y + y, class: `name ${name} ${more}`, "font-size": size, "font-weight": weight }, said);
}
