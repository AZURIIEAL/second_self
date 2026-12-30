/** The marks the map is drawn with. */

import { projectName, svg } from "./dom.js";
import { SHORE, shore } from "./islands.js";
import { widthOf } from "./labels.js";
import { fileAddress, fileName } from "./ties.js";

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").WorkTie} WorkTie */
/** @typedef {import("./islands.js").Place} Place */
/** @typedef {import("./islands.js").Island} Island */
/** @typedef {import("./islands.js").Box} Box */

const WAVE = 2400; // milliseconds in which the wave of a working agent runs out
export const HEADING = { size: 13.5, weight: 600 }; // the name of a project
const PLATE = { size: 11.5, weight: 400 };
const BIG_PLATE = { size: 15, weight: 600 };

/** @param {(string | false | undefined)[]} names */
const classes = (...names) => names.filter(Boolean).join(" ");

/** @param {ThreadSummary} thread @param {Place} place @param {{ faded?: boolean, picked?: boolean, pointed?: boolean }} how */
export function dotMark(thread, { x, y, r }, { faded, picked, pointed }) {
  return svg("circle", { cx: x, cy: y, r, class: classes("work", thread.layer, faded && "faded", (picked || pointed) && "shown") });
}

/** The same rings as in the band of agents: turning lime at work, open when it is your turn. @param {Place} place @param {boolean} working */
export function agentMark({ x, y, r }, working) {
  return svg("g", { class: "agent", transform: `translate(${x} ${y})` }, ...(working ? ["seat", "ring", "wave"] : ["open"]).map((name) => {
    const ring = svg("circle", { r: r + 6, class: name });
    // The map is drawn again and again, so the wave goes on where the one before it was.
    if (name === "wave") ring.style.animationDelay = `-${Date.now() % WAVE}ms`;
    return ring;
  }));
}

/** @param {Place} a @param {Place} b @param {number} strength @param {{ near?: boolean, faded?: boolean, across?: boolean }} how `across`: from one project to another */
export function tieMark(a, b, strength, { near, faded, across }) {
  return svg("line", { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: classes("tie", near && "near", faded && "faded", across && "across"), "stroke-width": (near ? 1.3 : 0.9) + Math.min(1.5, strength * 0.16) });
}

/** @param {Place[]} places @param {boolean} pointed */
export function islandMark(places, pointed) {
  return svg("path", { class: classes("island", pointed && "shown"), "stroke-width": 2 * SHORE, d: `M${shore(places).map(({ x, y }) => `${x} ${y}`).join("L")}Z` });
}

/** Links in the picture are for the pointer: the lists beside it have them for the keyboard. @param {Island} island */
export function islandName({ project, x, y }) {
  return svg("a", { href: `#/memories?project=${encodeURIComponent(project)}`, tabindex: -1, class: "project", "data-project": project }, svg("text", { x, y, "text-anchor": "middle", "font-size": HEADING.size }, projectName(project)));
}

/** @param {Island} island @returns {Box} */
export function islandNameBox({ project, x, y }) {
  const w = widthOf(projectName(project), HEADING.size, HEADING.weight) + 8;
  return { x: x - w / 2, y: y - 18, w, h: 25 };
}

/** A file on a tie. Pressing it shows everything that used it. @param {WorkTie} tie */
export function filePlate(tie) {
  const [first = "", ...others] = tie.files;
  const name = `${fileName(first).split("/").at(-1)}${others.length ? ` +${others.length}` : ""}`;
  const w = widthOf(name, PLATE.size, PLATE.weight) + 14;
  const mark = svg("a", { href: fileAddress(first), tabindex: -1, class: "file" },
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
