/** The picture of all work: every island, as it looks from where you are. */

import { NARROW } from "./around.js";
import { grown } from "./camera.js";
import { isOnLand } from "./coast.js";
import { onGround } from "./grounds.js";
import { SHORE, shore } from "./islands.js";
import { Labels, labelMark } from "./labels.js";
import { islandMark, islandName, islandNameBox, tieMark } from "./marks.js";
import { boxes, dots, rings } from "./pictures.js";

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").WorkTie} WorkTie */
/** @typedef {import("./camera.js").Camera} Camera */
/** @typedef {import("./islands.js").Place} Place */
/** @typedef {import("./islands.js").Island} Island */
/** @typedef {import("./labels.js").Label} Label */
/** @typedef {import("./labels.js").Side} Side */
/** @typedef {import("./marks.js").Tab} Tab */
/** @typedef {import("./pictures.js").Scene} Scene */
/**
 * @typedef {object} View what there is to see, and from where
 * @property {Island[]} islands
 * @property {Camera} camera
 * @property {Set<WorkTie>} backbone the lines that are there from afar as well
 * @property {Set<string> | null} found what was searched for
 * @property {string} project whose name the pointer is on
 * @property {Map<string, Label>} names those that were there before: while you move, they stay with their dots
 */

const NAMED = 60; // how many pieces of work may show their name, if there is room
const TELLS = 1.5; // from this close on, work in the archive says its name, and the way to its memories is open
const ALL_LINES = 2; // from this close on, every line is there
const [TOP, EDGE] = [22, 8]; // a tab stays this far on the page for as long as its island is there
/** @type {Side[]} */
const BESIDE = ["right", "left", "below", "above"];
/** @type {Side[]} */
const ANYWHERE = [...BESIDE, "above left", "above right", "below left", "below right"];

/** @param {Scene} scene @param {Map<string, Place>} places @param {View} view @returns {{ marks: SVGElement[], names: Map<string, Label> }} */
export function allWork(scene, places, view) {
  const { threads, ties, pointed, moving, locked, over, hues, whose } = scene;
  const { islands, camera, found, project } = view;
  const near = pointed === null ? null : new Set([pointed, ...ties.of(pointed).map(({ id }) => id)]);
  const faded = (/** @type {string} */ id) => (found ? !found.has(id) : near ? !near.has(id) : project !== "" && threads.get(id)?.project !== project);
  /** @type {SVGElement[]} Between two islands a line is a way over the sea: it goes under all land, unless you point at it. */
  const ways = [];
  const lines = ties.all.flatMap((tie) => {
    const { one, other, strength } = tie;
    const [a, b] = [places.get(one), places.get(other)];
    const on = pointed !== null && (one === pointed || other === pointed);
    if (!a || !b || (!on && camera.close < ALL_LINES && !view.backbone.has(tie))) return [];
    const home = threads.get(one)?.project ?? "";
    const across = home !== threads.get(other)?.project;
    const line = tieMark(a, b, strength, { near: on, slight: !view.backbone.has(tie), faded: near ? !on : faded(one) || faded(other), across, hue: hues.get(home) });
    if (across && !on) ways.push(line);
    return across && !on ? [] : [line];
  });
  const lands = islands.map((island) => ({ island, on: island.ids.flatMap((id) => places.get(id) ?? []) }));
  const tabs = lands.flatMap(({ island, on }) => tabOf(island.project, on, scene, camera));
  const names = moving ? view.names : namesOf(scene, places, view, tabs, faded, near);
  const grounds = new Map(moving ? [] : lands.map(({ island, on }) => [island.project, shore(on)]));
  const written = [...names].flatMap(([id, label]) => {
    const [place, home] = [places.get(id), threads.get(id)?.project ?? ""];
    if (!place) return [];
    const ground = grounds.get(home);
    const { x, y, w, h } = label.box;
    // The edge of a name has the colour of what is under it: of its island, or of the sheet.
    const onLand = ground && isOnLand(ground, { x: x + w / 2, y: y + h / 2 }, SHORE * grown(camera));
    return [onGround(labelMark(label, place, faded(id) ? "faded" : view.names.has(id) || view.names.size === 0 ? "" : "fresh"), onLand ? hues.get(home) : undefined)];
  });
  return {
    marks: [
      ...ways,
      ...lands.map(({ island, on }) => islandMark(island.project, on, island.project === project, hues.get(island.project), grown(camera))),
      ...lines, ...dots(scene, places, faded), ...written, ...rings(scene, places),
      ...tabs.map((tab) => islandName(tab, { locked: locked.has(tab.project), near: over === tab.project, hue: hues.get(tab.project), whose })),
    ],
    names,
  };
}

/** @param {Scene} scene @param {Map<string, Place>} places @param {View} view @param {Tab[]} tabs @param {(id: string) => boolean} faded @param {Set<string> | null} near @returns {Map<string, Label>} */
function namesOf(scene, places, { camera, found }, tabs, faded, near) {
  const { threads, ties, agents, width, height, pointed, tip, lens } = scene;
  const only = found ?? near;
  const tells = camera.close >= TELLS;
  if (width < NARROW && !tells && !only) return new Map(); // there, pointing at a dot still tells its name
  const isHere = (/** @type {string} */ id) => {
    const place = places.get(id);
    return place !== undefined && place.x > 0 && place.y > 0 && place.x < width && place.y < height;
  };
  const labels = new Labels(width, height, [...boxes(scene, places, (id) => isHere(id) && !faded(id)), ...tabs.map(islandNameBox), lens, ...(tip ? [tip] : [])]);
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

/**
 * The tab stands on the coast. When that is out of sight it stays at the edge of the page, so that you know where you
 * are. @param {string} project @param {Place[]} on @param {Scene} scene @param {Camera} camera @returns {Tab[]} none if you hardly see the island
 */
function tabOf(project, on, { width, height, over }, camera) {
  const land = SHORE * grown(camera);
  const [left, right] = [Math.min(...on.map(({ x }) => x)) - land, Math.max(...on.map(({ x }) => x)) + land];
  const [top, bottom] = [Math.min(...on.map(({ y }) => y)) - land, Math.max(...on.map(({ y }) => y)) + land];
  const middle = (left + right) / 2;
  if (bottom < TOP || top > height - TOP || middle < 0 || middle > width) return [];
  const isAt = left < width / 2 && right > width / 2 && top < height / 2 && bottom > height / 2;
  const tab = { project, x: middle, y: Math.max(TOP, top - 6), open: camera.close >= TELLS && (isAt || over === project) };
  const { x, w } = islandNameBox(tab);
  const inside = Math.max(EDGE, Math.min(width - EDGE - w, x));
  return [{ ...tab, x: tab.x + inside - x }];
}
