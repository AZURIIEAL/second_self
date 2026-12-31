/** The marks the map is drawn with. */

import { projectName, svg } from "./dom.js";
import { onGround } from "./grounds.js";
import { coast } from "./coast.js";
import { SHORE } from "./islands.js";
import { widthOf } from "./labels.js";
import { fileAddress, fileName } from "./ties.js";

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").WorkTie} WorkTie */
/** @typedef {import("./islands.js").Place} Place */
/** @typedef {{ project: string, x: number, y: number, open: boolean }} Tab `open`: you are close enough to go into its memories */
/** @typedef {import("./islands.js").Box} Box */
/** @typedef {import("./whose.js").Whose} Whose */

const WAVE = 2400; // milliseconds in which the wave of a working agent runs out
const HEADING = { size: 14, weight: 650 }; // the name of a project
const TAB = { beside: 11, above: 18, high: 26, rx: 8 }; // the ground that name stands on
const LOCK = { gap: 6, scale: 0.72, room: 27 }; // beside that tab
const MORE = { size: 13, weight: 500, gap: 8 }; // the way to its memories, beside the lock
const MEMORIES = "Memories";
const BODY = "M6 11h12v9H6Z";
const OPEN = "M8.5 11V7.4a3.5 3.5 0 0 1 6.7-1.4";
const SHUT = "M8.5 11V8a3.5 3.5 0 0 1 7 0v3";
const PLATE = { size: 11.5, weight: 400 };
const BIG_PLATE = { size: 15, weight: 600 };

/** @param {(string | false | undefined)[]} names */
const classes = (...names) => names.filter(Boolean).join(" ");

/** @param {ThreadSummary} thread @param {Place} place @param {{ faded?: boolean, picked?: boolean, pointed?: boolean, hue: number | undefined }} how */
export function dotMark(thread, { x, y, r }, { faded, picked, pointed, hue }) {
  return onGround(svg("circle", { cx: x, cy: y, r, class: classes("work", thread.layer, faded && "faded", (picked || pointed) && "shown") }), hue);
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

/** @param {Place} a @param {Place} b @param {number} strength @param {{ near?: boolean, faded?: boolean, across?: boolean, slight?: boolean, hue?: number | undefined }} how `across`: from one project to another; `slight`: there are stronger ones */
export function tieMark(a, b, strength, { near, faded, across, slight, hue }) {
  return onGround(svg("line", { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: classes("tie", near && "near", faded && "faded", across && "across", slight && !near && "slight"), "stroke-width": (near ? 1.4 : 1.1) + Math.min(0.9, strength * 0.1) }), across ? undefined : hue);
}

/** @param {string} project @param {Place[]} places @param {boolean} pointed @param {number | undefined} hue @param {number} grown how much bigger it looks from here */
export function islandMark(project, places, pointed, hue, grown) {
  const d = coast(places);
  const wide = 2 * SHORE * grown;
  return onGround(svg("g", { "data-island": project, class: classes("land", pointed && "shown") },
    svg("path", { class: "coast", "stroke-width": wide + 2.4, d }), svg("path", { class: "island", "stroke-width": wide, d })), hue);
}

/** @param {string} project */
const tabWidth = (project) => widthOf(projectName(project), HEADING.size, HEADING.weight) + 2 * TAB.beside;

/**
 * Pressing the tab brings you closer. Once you are, the way to the memories of the project stands beside it. This is
 * for the pointer: the lists beside the map have the links for the keyboard, and Team has the locks.
 * @param {Tab} tab @param {{ locked: boolean, near: boolean, hue: number | undefined, whose: Whose }} how `near`: is the pointer on this island?
 */
export function islandName({ project, x, y, open }, { locked, near, hue, whose }) {
  const width = tabWidth(project);
  const beside = x + width / 2 + (whose.mine ? LOCK.room : 2);
  return onGround(svg("g", { "data-island": project },
    svg("g", { class: "project", "data-project": project },
      svg("rect", { class: "tab", x: x - width / 2, y: y - TAB.above, width, height: TAB.high, rx: TAB.rx }),
      svg("text", { x, y, "text-anchor": "middle", "font-size": HEADING.size, "font-weight": HEADING.weight }, projectName(project))),
    whose.mine && svg("g", { class: classes("lock", locked && "shut", (near || open) && "near"), "data-lock": project, transform: `translate(${x + width / 2 + LOCK.gap} ${y})` },
      svg("rect", { x: -4, y: -17, width: 25, height: 25, rx: 6 }),
      svg("g", { transform: `translate(${-5 * LOCK.scale} -14) scale(${LOCK.scale})` }, svg("path", { class: "body", d: BODY }), svg("path", { d: locked ? SHUT : OPEN }))),
    open && svg("a", { href: `${whose.chats}?project=${encodeURIComponent(project)}`, tabindex: -1, class: "memories" },
      svg("text", { x: beside + MORE.gap, y, "font-size": MORE.size, "font-weight": MORE.weight }, whose.mine ? MEMORIES : "Chats"))), hue);
}

/** The tab and what is beside it. @param {{ project: string, x: number, y: number, open?: boolean }} tab @returns {Box} */
export function islandNameBox({ project, x, y, open }) {
  const width = tabWidth(project);
  return { x: x - width / 2, y: y - TAB.above, w: width + LOCK.room + (open ? MORE.gap + widthOf(MEMORIES, MORE.size, MORE.weight) : 0), h: TAB.high };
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
