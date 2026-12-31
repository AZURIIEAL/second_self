/** The marks the map is drawn with. */

import { projectName, svg } from "./dom.js";
import { colourOf, heatOf } from "./heat.js";
import { widthOf } from "./labels.js";
import { fileAddress, fileName } from "./ties.js";

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").WorkTie} WorkTie */
/** @typedef {import("./circles.js").Place} Place */
/** @typedef {{ project: string, said: string, x: number, y: number, left: boolean, open: boolean }} Tab `x`: its middle; `left`: it is on the left of the circles; `open`: you are close enough to go into its memories */
/** @typedef {import("./circles.js").Box} Box */
/** @typedef {import("./whose.js").Whose} Whose */

const WAVE = 2400; // milliseconds in which the wave of a working agent runs out
export const HEADING = { size: 14, weight: 650 }; // the name of a project
export const TAB = { beside: 11, above: 18, high: 26, rx: 8 }; // the ground that name stands on
const LOCK = { gap: 6, scale: 0.72, wide: 16, room: 27 }; // beside that tab
const MORE = { size: 13, weight: 500, gap: 8 }; // the way to its memories, beside the lock
const MEMORIES = "Memories";
const COUNT = { size: 11.5, weight: 400 };
const BODY = "M6 11h12v9H6Z";
const OPEN = "M8.5 11V7.4a3.5 3.5 0 0 1 6.7-1.4";
const SHUT = "M8.5 11V8a3.5 3.5 0 0 1 7 0v3";
const PLATE = { size: 11.5, weight: 400 };
const BIG_PLATE = { size: 15, weight: 600 };

/** @param {(string | false | undefined)[]} names */
const classes = (...names) => names.filter(Boolean).join(" ");

/** @param {ThreadSummary} thread @param {Place} place @param {{ faded?: boolean, picked?: boolean, pointed?: boolean }} how */
export function dotMark(thread, { x, y, r }, { faded, picked, pointed }) {
  const mark = svg("circle", { cx: x, cy: y, r, class: classes("work", faded && "faded", (picked || pointed) && "shown") });
  const { hot, warm } = colourOf(heatOf(thread));
  mark.style.setProperty("--hot-share", `${hot}%`);
  mark.style.setProperty("--warm-share", `${warm}%`);
  return mark;
}

/** The same rings as in the band of agents: orange at work, open when it is your turn. @param {Place} place @param {boolean} working */
export function agentMark({ x, y, r }, working) {
  return svg("g", { class: "agent", transform: `translate(${x} ${y})` }, ...(working ? ["seat", "ring", "wave"] : ["open"]).map((name) => {
    const ring = svg("circle", { r: r + 6, class: name });
    // The map is drawn again and again, so the wave goes on where the one before it was.
    if (name === "wave") ring.style.animationDelay = `-${Date.now() % WAVE}ms`;
    return ring;
  }));
}

/** @param {Place} a @param {Place} b @param {number} strength @param {{ near?: boolean }} how */
export function tieMark(a, b, strength, { near }) {
  return svg("line", { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: classes("tie", near && "near"), "stroke-width": (near ? 1.4 : 1.1) + Math.min(0.9, strength * 0.1) });
}

/** @param {{ x: number, y: number }} middle @param {number} r @param {string} [name] */
export const circleMark = (middle, r, name) => svg("circle", { cx: middle.x, cy: middle.y, r, class: classes("circle", name) });

/** How many messages ago a circle is, written on it. @param {{ x: number, y: number, said: string }} count */
export const countMark = ({ x, y, said }) => svg("text", { x, y: y + 4, class: "count", "text-anchor": "middle", "font-size": COUNT.size }, said);

/** @param {{ x: number, y: number, said: string }} count @returns {Box} */
export function countBox({ x, y, said }) {
  const w = widthOf(said, COUNT.size, COUNT.weight) + 8;
  return { x: x - w / 2, y: y - 9, w, h: 18 };
}

/** All the ground of a project: pressing it brings you closer. @param {import("./circles.js").Slice} slice @param {{ x: number, y: number }} middle @param {number} r @param {boolean} shown */
export function sliceMark({ project, from, span }, { x, y }, r, shown) {
  const on = (/** @type {number} */ turn) => `${(x + r * Math.cos(turn)).toFixed(1)} ${(y + r * Math.sin(turn)).toFixed(1)}`;
  return svg("path", { "data-slice": project, class: classes("slice", shown && "shown"), d: `M${x.toFixed(1)} ${y.toFixed(1)}L${on(from)}A${r.toFixed(1)} ${r.toFixed(1)} 0 ${span > Math.PI ? 1 : 0} 1 ${on(from + span)}Z` });
}

/** @param {string} said */
const tabWidth = (said) => widthOf(said, HEADING.size, HEADING.weight) + 2 * TAB.beside;

/**
 * Pressing the name brings you closer. Once you are, the way to the memories of the project stands beside it, on the
 * side away from the circles. This is for the pointer: the lists beside the map have the links for the keyboard, and
 * Team has the locks.
 * @param {Tab} tab @param {{ locked: boolean, near: boolean, whose: Whose }} how `near`: is the pointer on this project?
 */
export function tabMark({ project, said, x, y, left, open }, { locked, near, whose }) {
  const half = tabWidth(said) / 2;
  const beside = half + (whose.mine ? LOCK.room : 2) + MORE.gap;
  return svg("g", { "data-slice": project },
    svg("g", { class: "project", "data-project": project },
      svg("title", {}, projectName(project)),
      svg("rect", { class: "tab", x: x - half, y: y - TAB.above, width: 2 * half, height: TAB.high, rx: TAB.rx }),
      svg("text", { x, y, "text-anchor": "middle", "font-size": HEADING.size, "font-weight": HEADING.weight }, said)),
    whose.mine && svg("g", { class: classes("lock", locked && "shut", (near || open) && "near"), "data-lock": project, transform: `translate(${left ? x - half - LOCK.gap - LOCK.wide : x + half + LOCK.gap} ${y})` },
      svg("rect", { x: -4, y: -17, width: 25, height: 25, rx: 6 }),
      svg("g", { transform: `translate(${-5 * LOCK.scale} -14) scale(${LOCK.scale})` }, svg("path", { class: "body", d: BODY }), svg("path", { d: locked ? SHUT : OPEN }))),
    open && svg("a", { href: `${whose.chats}?project=${encodeURIComponent(project)}`, tabindex: -1, class: "memories" },
      svg("text", { x: left ? x - beside : x + beside, y, "text-anchor": left ? "end" : "start", "font-size": MORE.size, "font-weight": MORE.weight }, whose.mine ? MEMORIES : "Chats")));
}

/** The name and what is beside it. @param {Omit<Tab, "project">} tab @returns {Box} */
export function tabBox({ said, x, y, left, open }) {
  const [width, beside] = [tabWidth(said), LOCK.room + (open ? MORE.gap + widthOf(MEMORIES, MORE.size, MORE.weight) : 0)];
  return { x: x - width / 2 - (left ? beside : 0), y: y - TAB.above, w: width + beside, h: TAB.high };
}

/** A file on a tie. Pressing it shows everything that used it. @param {WorkTie} tie @param {Whose} whose */
export function filePlate(tie, whose) {
  const [first = "", ...others] = tie.files;
  const name = `${fileName(first).split("/").at(-1)}${others.length ? ` +${others.length}` : ""}`;
  const w = widthOf(name, PLATE.size, PLATE.weight) + 14;
  const mark = svg("a", { href: fileAddress(first, whose), tabindex: -1, class: "file" },
    svg("title", {}, tie.files.slice(0, 12).join("\n")),
    svg("rect", { x: -w / 2, y: -10, width: w, height: 20, rx: 5 }),
    svg("text", { y: 4, "text-anchor": "middle", "font-size": PLATE.size }, name));
  return { mark, w, h: 20 };
}

/** The file you are in front of. @param {string} path @param {number} x @param {number} y */
export function bigFilePlate(path, x, y) {
  const name = fileName(path);
  const w = widthOf(name, BIG_PLATE.size, BIG_PLATE.weight) + 44;
  const mark = svg("g", { class: "file big", transform: `translate(${x} ${y})` },
    svg("rect", { x: -w / 2, y: -18, width: w, height: 36, rx: 9 }),
    svg("path", { d: "M-5-7h6l4 4v10H-5ZM1-7v4h4", transform: `translate(${-w / 2 + 18} 0)` }),
    svg("text", { x: -w / 2 + 31, y: 5.4, "font-size": BIG_PLATE.size, "font-weight": BIG_PLATE.weight }, name));
  return { mark, box: { x: x - w / 2, y: y - 18, w, h: 36 } };
}
