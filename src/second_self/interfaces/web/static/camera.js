/**
 * How close you are to the map, and which part of it you see. Nothing here draws anything.
 *
 * Going closer moves the dots apart much faster than it makes them bigger. That makes room for names.
 */

/** @typedef {import("./circles.js").Place} Place */
/** @typedef {{ close: number, x: number, y: number }} Camera `close`: 1 shows all of it; `x` and `y`: where its corner is on the page */
/** @typedef {{ width: number, height: number }} Size */
/** @typedef {{ x: number, y: number }} Point */

/** @type {Readonly<Camera>} */
export const WHOLE = { close: 1, x: 0, y: 0 };
export const CLOSEST = 8;
const GROWS = 0.34; // how much of going closer makes a dot bigger
const BEYOND = 0.35; // how far you can look past the edge, as a share of the page, so that a project there can be in the middle
const AROUND = { x: 130, y: 84 }; // what stays free around a project you go to, for the names on its edge
const ONTO = { least: 1.7, most: 4.2 }; // how close you get to a project: a small one does not fill the page

/** How much bigger things on the map look from here. @param {Camera} camera */
export const grown = ({ close }) => close ** GROWS;

/** Where something on the map is on the page. @template {Place} Any @param {Camera} camera @param {Any} place @returns {Any} */
export const seen = (camera, place) => ({ ...place, x: place.x * camera.close + camera.x, y: place.y * camera.close + camera.y, r: place.r * grown(camera) });

/** Come closer to a point, which stays where it is on the page. @param {Camera} camera @param {number} times @param {Point} at @param {Size} size @returns {Camera} */
export function closer(camera, times, at, size) {
  const close = Math.min(CLOSEST, Math.max(1, camera.close * times));
  const by = close / camera.close;
  return kept({ close, x: at.x - (at.x - camera.x) * by, y: at.y - (at.y - camera.y) * by }, size);
}

/** @param {Camera} camera @param {number} x @param {number} y @param {Size} size @returns {Camera} */
export const moved = (camera, x, y, size) => kept({ ...camera, x: camera.x + x, y: camera.y + y }, size);

/** Go to a project, so that it fills what you see of the map. @param {Place[]} places what is on it @param {Size} size @param {{ top: number, bottom: number }} inSight the map can be higher than the window @returns {Camera} */
export function onto(places, { width, height }, inSight) {
  const [xs, ys] = [places.map(({ x }) => x), places.map(({ y }) => y)];
  const [left, right, top, bottom] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const room = Math.min(Math.max(1, width - 2 * Math.min(AROUND.x, width / 5)) / (right - left), Math.max(1, inSight.bottom - inSight.top - 2 * AROUND.y) / (bottom - top));
  const close = Math.min(ONTO.most, Math.max(ONTO.least, room));
  return kept({ close, x: width / 2 - ((left + right) / 2) * close, y: (inSight.top + inSight.bottom) / 2 - ((top + bottom) / 2) * close }, { width, height });
}

/** The same view on a page of another size. @param {Camera} camera @param {Size} was @param {Size} now @returns {Camera} */
export const resized = ({ close, x, y }, was, now) => kept({ close, x: (x / was.width) * now.width, y: (y / was.height) * now.height }, now);

/** @param {Camera} from @param {Camera} to @param {number} share from 0 to 1 @returns {Camera} */
export function between(from, to, share) {
  const part = (/** @type {keyof Camera} */ name) => from[name] + (to[name] - from[name]) * share;
  return share === 1 ? to : { close: part("close"), x: part("x"), y: part("y") };
}

/** The map never leaves the page. @param {Camera} camera @param {Size} size @returns {Camera} */
function kept({ close, x, y }, { width, height }) {
  const within = (/** @type {number} */ at, /** @type {number} */ long) => {
    const beyond = BEYOND * long * (1 - 1 / close);
    return Math.min(beyond, Math.max(long - long * close - beyond, at));
  };
  return { close, x: within(x, width), y: within(y, height) };
}
