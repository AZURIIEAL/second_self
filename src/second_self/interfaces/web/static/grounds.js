/**
 * A pale colour for the island of each project, so that you see where one ends and the next begins.
 * A project keeps its colour, also tomorrow and in another size of window.
 */

/** @typedef {import("./islands.js").Island} Island */
/** @typedef {import("./islands.js").Place} Place */
/** @typedef {Map<string, number>} Hues for each project its place on the colour circle, in degrees */

// Red is for trouble and lime for an agent, so both are left out. How pale they are is in map.css.
const HUES = [260, 60, 155, 345, 225, 90, 300, 190];
const KEPT = "hues";

/** @param {import("./whose.js").Whose} whose @returns {Hues} */
export const readHues = ({ kept }) => new Map(Object.entries(JSON.parse(localStorage.getItem(kept + KEPT) ?? "{}")));

/** @param {Hues} hues @param {import("./whose.js").Whose} whose */
export const keepHues = (hues, { kept }) => localStorage.setItem(kept + KEPT, JSON.stringify(Object.fromEntries(hues)));

/**
 * A new project gets the colour that is least like those around it.
 * @param {Island[]} islands @param {Map<string, Place>} places @param {Hues} known @returns {Hues}
 */
export function giveHues(islands, places, known) {
  const hues = new Map(known);
  for (const island of islands) {
    if (hues.has(island.project)) continue;
    const around = islands.flatMap((other) => {
      const hue = hues.get(other.project);
      return hue === undefined ? [] : [{ hue, away: between(island, other, places) }];
    });
    const clash = (/** @type {number} */ hue) => around.reduce((sum, other) => sum + likeness(hue, other.hue) / other.away ** 2, 0);
    const [best = 0] = [...HUES].sort((a, b) => clash(a) - clash(b));
    hues.set(island.project, best);
  }
  return hues;
}

/** @template {SVGElement} Made @param {Made} element what stands on the island @param {number | undefined} hue */
export function onGround(element, hue) {
  if (hue !== undefined) element.style.setProperty("--hue", String(hue));
  return element;
}

/** 1 for the same colour, and next to nothing for one that nobody would mix up with it. @param {number} a @param {number} b */
const likeness = (a, b) => ((1 + Math.cos(((a - b) * Math.PI) / 180)) / 2) ** 6;

/** How far apart two islands are where they are closest. @param {Island} one @param {Island} other @param {Map<string, Place>} places */
function between(one, other, places) {
  const [here, there] = [one, other].map(({ ids }) => ids.flatMap((id) => places.get(id) ?? []));
  return Math.max(1, Math.min(...(here ?? []).flatMap((a) => (there ?? []).map((b) => Math.hypot(a.x - b.x, a.y - b.y)))));
}
