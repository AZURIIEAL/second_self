/** The picture of all work: the circles around now, as they look from where you are. */

import { NARROW } from "./around.js";
import { seen } from "./camera.js";
import { Labels, cover, labelMark } from "./labels.js";
import { circleMark, countBox, countMark, sliceMark, tabBox, tabMark, tieMark } from "./marks.js";
import { boxes, dots, rings } from "./pictures.js";
import { sliceAt, tabsOf } from "./tabs.js";

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./camera.js").Camera} Camera */
/** @typedef {import("./camera.js").Point} Point */
/** @typedef {import("./circles.js").Box} Box */
/** @typedef {import("./circles.js").Layout} Layout */
/** @typedef {import("./circles.js").Place} Place */
/** @typedef {import("./labels.js").Label} Label */
/** @typedef {import("./labels.js").Side} Side */
/** @typedef {import("./pictures.js").Scene} Scene */
/** @typedef {{ x: number, y: number, said: string }} Count */
/**
 * @typedef {object} View what there is to see, and from where
 * @property {Layout} layout
 * @property {Camera} camera
 * @property {Set<string> | null} found what was searched for
 * @property {string} project whose name the pointer is on
 * @property {Map<string, Label>} names those that were there before: while you move, they stay with their dots
 */

const NAMED = 60; // how many pieces of work may show their name, if there is room
const TELLS = 1.5; // from this close on, work in the archive says its name, and the way to its memories is open
/** @type {Side[]} */
const BESIDE = ["right", "left", "below", "above"];
/** @type {Side[]} */
const ANYWHERE = [...BESIDE, "above left", "above right", "below left", "below right"];

/** @param {Scene} scene @param {Map<string, Place>} places @param {View} view @returns {{ marks: SVGElement[], names: Map<string, Label> }} */
export function allWork(scene, places, view) {
  const { threads, ties, pointed, moving, locked, over, whose } = scene;
  const { layout, camera, found, project } = view;
  const near = pointed === null ? null : new Set([pointed, ...ties.of(pointed).map(({ id }) => id)]);
  const faded = (/** @type {string} */ id) => (found ? !found.has(id) : near ? !near.has(id) : project !== "" && threads.get(id)?.project !== project);
  const middle = seen(camera, { ...layout.middle, r: 0 });
  // The circles are about time. What was done to the same files shows for the work you point at.
  const lines = pointed === null ? [] : ties.of(pointed).flatMap(({ id, tie }) => {
    const [a, b] = [places.get(pointed), places.get(id)];
    return a && b ? [tieMark(a, b, tie.strength, { near: true })] : [];
  });
  const tabs = tabsOf(layout, camera, places, scene, (one, isAt) => camera.close >= TELLS && (isAt || over === one));
  const counts = countsOf(layout, camera, places, scene);
  const names = moving ? view.names : namesOf(scene, places, view, [...tabs.map(tabBox), ...counts.map(countBox)], faded, near);
  const written = [...names].flatMap(([id, label]) => {
    const place = places.get(id);
    return place ? [labelMark(label, place, faded(id) ? "faded" : view.names.has(id) || view.names.size === 0 ? "" : "fresh")] : [];
  });
  return {
    marks: [
      circleMark(middle, layout.edge * camera.close, "edge"),
      ...layout.circles.map(({ r }) => circleMark(middle, r * camera.close)),
      ...layout.slices.map((slice) => sliceMark(slice, middle, layout.edge * camera.close, slice.project === (project || over))),
      ...counts.map(countMark), ...lines, ...dots(scene, places, faded), ...written, ...rings(scene, places),
      ...tabs.map((tab) => tabMark(tab, { locked: locked.has(tab.project), near: over === tab.project, whose })),
    ],
    names,
  };
}

/** How many messages ago each circle is: at the top, or beside the slice you are in when the top is out of sight. @param {Layout} layout @param {Camera} camera @param {Map<string, Place>} places @param {Scene} scene @returns {Count[]} */
function countsOf(layout, camera, places, { width, height }) {
  const middle = seen(camera, { ...layout.middle, r: 0 });
  const isTop = middle.x > 0 && middle.x < width && middle.y > height / 3;
  const at = isTop ? undefined : sliceAt(layout, camera, { width, height });
  const work = [...places.values()].map(({ x, y, r }) => ({ x: x - r, y: y - r, w: 2 * r, h: 2 * r }));
  return layout.circles.flatMap(({ messages, r }) => (at ? [at.from, at.from + at.span] : [-Math.PI / 2])
    .map((turn) => ({ x: middle.x + r * camera.close * Math.cos(turn), y: middle.y + r * camera.close * Math.sin(turn), said: String(messages) }))
    .filter((count) => count.x > 20 && count.y > 14 && count.x < width - 20 && count.y < height - 14 && !work.some((dot) => cover(dot, countBox(count)))).slice(0, 1));
}

/** @param {Scene} scene @param {Map<string, Place>} places @param {View} view @param {Box[]} taken @param {(id: string) => boolean} faded @param {Set<string> | null} near @returns {Map<string, Label>} */
function namesOf(scene, places, { camera, found }, taken, faded, near) {
  const { threads, ties, agents, width, height, pointed, tip, lens } = scene;
  const only = found ?? near;
  const tells = camera.close >= TELLS;
  if (width < NARROW && !tells && !only) return new Map(); // there, pointing at a dot still tells its name
  const isHere = (/** @type {string} */ id) => {
    const place = places.get(id);
    return place !== undefined && place.x > 0 && place.y > 0 && place.x < width && place.y < height;
  };
  const labels = new Labels(width, height, [...boxes(scene, places, (id) => isHere(id) && !faded(id)), ...taken, lens, ...(tip ? [tip] : [])]);
  const wanted = [...threads.values()].filter(({ id, layer }) => isHere(id) && (only ? only.has(id) : tells || layer !== "archive" || agents.has(id)));
  for (const thread of inTurn(wanted, ties).slice(0, NAMED)) {
    const place = places.get(thread.id);
    if (!place || thread.id === pointed) continue; // that one has its name in the tip
    const [active, busy] = [thread.layer === "active", agents.has(thread.id)];
    labels.write(thread.id, thread.name, place, place.r + (busy ? 15 : 6), {
      size: active ? 14 : 12.5, weight: active ? 600 : thread.layer === "recent" ? 500 : 400, name: thread.layer,
      most: tells ? 250 : only ? 200 : 170, sides: busy ? ANYWHERE : BESIDE, always: busy, shorter: tells,
    });
  }
  return new Map(labels.written.map((label) => [label.of, label]));
}

/** What is near comes first, then what is most tied up with the rest. @param {ThreadSummary[]} threads @param {import("./ties.js").Ties} ties */
function inTurn(threads, ties) {
  const weight = (/** @type {ThreadSummary} */ { id, messages }) => 2 * ties.of(id).length + messages;
  const warm = threads.filter(({ layer }) => layer !== "archive").sort((a, b) => a.quiet_for - b.quiet_for);
  const cold = threads.filter(({ layer }) => layer === "archive").sort((a, b) => weight(b) - weight(a));
  return [...warm, ...cold];
}
