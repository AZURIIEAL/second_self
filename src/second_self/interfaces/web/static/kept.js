/**
 * A list that is drawn again and again. What still shows the same stays the same element, so nothing
 * jumps away under the pointer, and what is being typed is not lost.
 */

import { ago } from "./dom.js";

/** @typedef {[key: string, shows: unknown, draw: () => Element]} Item what it is, what it shows, and how to draw it */

export class Kept {
  /** @param {Element} parent */
  constructor(parent) {
    this.parent = parent;
    /** @type {Map<string, { shows: string, element: Element }>} */
    this.kept = new Map();
  }

  /** @param {Item[]} items */
  show(items) {
    const next = new Map(items.map(([key, shows, draw]) => {
      const [was, now] = [this.kept.get(key), JSON.stringify(shows)];
      return [key, was?.shows === now ? was : { shows: now, element: draw() }];
    }));
    this.kept = next;
    const elements = [...next.values()].map(({ element }) => element);
    const staying = new Set(elements);
    for (const child of [...this.parent.children]) if (!staying.has(child)) child.remove();
    let place = this.parent.firstElementChild;
    for (const element of elements) {
      if (element === place) place = place.nextElementSibling;
      else this.parent.insertBefore(element, place);
    }
    for (const time of /** @type {NodeListOf<HTMLElement>} */ (this.parent.querySelectorAll("time[data-at]"))) time.textContent = ago(Number(time.dataset.at));
  }
}
