/** The pictures of what is around one piece of work, or around one file. */

import { NARROW } from "./around.js";
import { Labels, cover, labelMark, shortened, widthOf } from "./labels.js";
import { agentMark, bigFilePlate, dotMark, filePlate, tieMark } from "./marks.js";
import { svg } from "./dom.js";

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./ties.js").Ties} Ties */
/** @typedef {import("./islands.js").Place} Place */
/** @typedef {import("./islands.js").Box} Box */
/** @typedef {import("./around.js").Spot} Spot */
/** @typedef {import("./around.js").Line} Line */
/** @typedef {import("./labels.js").Side} Side */
/**
 * @typedef {object} Scene
 * @property {Map<string, ThreadSummary>} threads
 * @property {Ties} ties
 * @property {Map<string, boolean>} agents for each piece of work with an agent: is it working?
 * @property {number} width
 * @property {number} height
 * @property {string | null} pointed the work the pointer is on
 * @property {Box | null} tip where the tip is, so that no name is under it
 * @property {Box} lens where the buttons are
 * @property {Set<string>} locked projects nobody else may ask about
 * @property {string} over the project whose island the pointer is on
 * @property {import("./grounds.js").Hues} hues the colour of each island
 * @property {import("./whose.js").Whose} whose
 * @property {boolean} moving names wait until everything has arrived
 */

const ALONG = [0.62, 0.72, 0.52, 0.8]; // where on a tie the name of its file can be
const RING = 8; // how far the ring of an agent reaches around its dot
const TITLE = { size: 16, weight: 600 };

/** @param {Scene} scene @param {Map<string, Spot>} places @param {Line[]} lines @param {string} id */
export function aroundOneWork(scene, places, lines, id) {
  const { threads, agents, moving, pointed } = scene;
  const middle = places.get(id);
  const thread = threads.get(id);
  if (!middle || !thread) return [];
  const drawn = lines.flatMap(({ one, other, tie, step }) => {
    const [a, b] = [places.get(one), places.get(other)];
    return a && b ? [tieMark(a, b, tie.strength, { near: step === 1 || pointed === one || pointed === other })] : [];
  });
  const name = shortened(thread.name, Math.min(280, scene.width - 24), TITLE.size, TITLE.weight);
  const half = widthOf(name, TITLE.size, TITLE.weight) / 2;
  const low = middle.y + middle.r + (agents.has(id) ? 31 : 23);
  const title = { x: middle.x - half - 4, y: low - 17, w: 2 * half + 8, h: 24 };
  const plates = moving || scene.width < NARROW ? [] : filesOn(scene, lines, places, [title, ...boxes(scene, places, () => true)]);
  return [
    ...drawn, ...dots(scene, places, () => false, id), ...(moving ? [] : nameEverything(scene, places, [title, ...plates.map(({ box }) => box)])), ...rings(scene, places),
    svg("text", { x: middle.x, y: low, class: "name active", "text-anchor": "middle", "font-size": TITLE.size, "font-weight": TITLE.weight }, name),
    ...plates.map(({ mark }) => mark),
  ];
}

/** @param {Scene} scene @param {Map<string, Spot>} places @param {string} path */
export function aroundOneFile(scene, places, path) {
  const [x, y] = [scene.width / 2, scene.height / 2];
  const { mark, box } = bigFilePlate(path, x, y);
  const lines = [...places.values()].map((place) => tieMark({ x, y, r: 0 }, place, 0, { near: place.step === 1 }));
  return [...lines, ...dots(scene, places, () => false), ...(scene.moving ? [] : nameEverything(scene, places, [box])), ...rings(scene, places), mark];
}

/** In front of something, everything around it has its name. @param {Scene} scene @param {Map<string, Spot>} places @param {Box[]} taken */
function nameEverything(scene, places, taken) {
  const { threads, agents, width, height } = scene;
  const labels = new Labels(width, height, [...taken, ...boxes(scene, places, () => true)]);
  const narrow = width < NARROW;
  for (const [id, place] of places) {
    const thread = threads.get(id);
    if (!thread || place.step === 0) continue;
    const [across, down] = [Math.cos(place.turn), Math.sin(place.turn)];
    const gap = place.r + (agents.has(id) ? 15 : 7);
    /** @type {Side[]} */
    const upright = down > 0 ? ["below", "above"] : ["above", "below"];
    /** @type {Side} */
    const outside = across > 0 ? "right" : "left";
    const close = place.step === 1;
    const room = (across > 0 ? width - place.x : place.x) - gap - 4;
    labels.write(id, thread.name, place, gap, {
      size: close ? 14 : 12.5, weight: close ? (thread.layer === "active" ? 600 : 500) : 400, name: `${thread.layer} ${close ? "close" : ""}`, always: close,
      most: narrow ? Math.min(150, 2 * Math.min(place.x, width - place.x) - 8) : Math.abs(across) < 0.3 ? 200 : Math.min(200, room), sides: narrow || Math.abs(across) < 0.3 ? [...upright, outside] : [outside, ...upright],
    });
  }
  return labels.written.flatMap((label) => {
    const place = places.get(label.of);
    return place ? [labelMark(label, place)] : [];
  });
}

/** Which file makes a tie, where there is room to say so. @param {Scene} scene @param {Line[]} lines @param {Map<string, Spot>} places @param {Box[]} taken */
function filesOn({ whose }, lines, places, taken) {
  const all = [...taken];
  return lines.flatMap(({ one, other, tie, step }) => {
    const [a, b] = [places.get(one), places.get(other)];
    if (!a || !b || step !== 1) return [];
    const { mark, w, h } = filePlate(tie, whose);
    for (const share of ALONG) {
      const [x, y] = [a.x + (b.x - a.x) * share, a.y + (b.y - a.y) * share];
      const box = { x: x - w / 2 - 3, y: y - h / 2 - 2, w: w + 6, h: h + 4 };
      if (all.some((other) => cover(box, other))) continue;
      all.push(box);
      mark.setAttribute("transform", `translate(${x} ${y})`);
      return [{ mark, box }];
    }
    return []; // the list beside the map names it too
  });
}

/** @param {Scene} scene @param {Map<string, Place>} places @param {(id: string) => boolean} faded @param {string} [picked] */
export function dots({ threads, pointed, hues }, places, faded, picked) {
  return [...places].flatMap(([id, place]) => {
    const thread = threads.get(id);
    return thread ? [dotMark(thread, place, { faded: faded(id), picked: id === picked, pointed: id === pointed, hue: hues.get(thread.project) })] : [];
  });
}

/** @param {Scene} scene @param {Map<string, Place>} places */
export function rings({ agents }, places) {
  return [...agents].flatMap(([id, working]) => {
    const place = places.get(id);
    return place ? [agentMark(place, working)] : [];
  });
}

/** Where no name can stand: on a dot, and on the ring around it. @param {Scene} scene @param {Map<string, Place>} places @param {(id: string) => boolean} counts @returns {Box[]} */
export function boxes({ agents }, places, counts) {
  return [...places].filter(([id]) => agents.has(id) || counts(id)).map(([id, { x, y, r }]) => {
    const far = r + (agents.has(id) ? RING : 0);
    return { x: x - far, y: y - far, w: 2 * far, h: 2 * far };
  });
}
