/** The buttons to come closer to the map, to step back, and to see all of it again. */

import { CLOSEST } from "./camera.js";
import { el, icon } from "./dom.js";

const STEP = 1.7;

/** @param {{ closer(times: number): void, whole(): void }} map */
export function lens(map) {
  const button = (/** @type {"plus" | "minus" | "whole"} */ drawing, /** @type {string} */ name, /** @type {string} */ key, /** @type {() => void} */ click) =>
    el("button", { type: "button", "aria-label": name, title: `${name} (${key})`, "aria-keyshortcuts": key, click }, icon(drawing));
  const near = button("plus", "Closer", "+", () => map.closer(STEP));
  const far = button("minus", "Further away", "-", () => map.closer(1 / STEP));
  const whole = button("whole", "See all of it", "0", () => map.whole());
  const element = el("div", { class: "lens", role: "group", "aria-label": "How close" }, near, far, whole);
  return {
    element,
    /** @param {number} close @param {boolean} works */
    update(close, works) {
      element.hidden = !works;
      near.disabled = close >= CLOSEST;
      far.disabled = whole.disabled = close <= 1;
    },
    /** Where it is on the map, so that no name is under it. @param {HTMLElement} stage */
    box(stage) {
      const [at, of] = [element.getBoundingClientRect(), stage.getBoundingClientRect()];
      return { x: at.x - of.x - 6, y: at.y - of.y - 6, w: at.width + 12, h: at.height + 12 };
    },
    /** @param {KeyboardEvent} event @returns {boolean} whether that was a key for this */
    press({ key }) {
      const pressed = { "+": near, "=": near, "-": far, 0: whole }[key];
      pressed?.click();
      return pressed !== undefined;
    },
  };
}
