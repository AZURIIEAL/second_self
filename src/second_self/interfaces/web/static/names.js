/** The names of the projects around the map, each with its lock. */

import { projectName, svg } from "./dom.js";
import { lockWords, setLock } from "./locks.js";

/** @typedef {import("./layout.js").Label} Label */
/** @typedef {{ whole: SVGGElement, place: () => void, lock: (locked: boolean) => void }} Name */

const LINE = 17;
const OPEN = "M8.5 11V7.4a3.5 3.5 0 0 1 6.7-1.4";
const SHUT = "M8.5 11V8a3.5 3.5 0 0 1 7 0v3";

export class ProjectNames {
  /** @param {() => Promise<void>} refresh reads again what is locked @param {(lock: Element | null, locked: boolean, words: string) => void} explain */
  constructor(refresh, explain) {
    this.refresh = refresh;
    this.explain = explain;
    this.element = svg("g");
    /** @type {Map<string, Name>} */
    this.named = new Map();
    this.drawn = "";
  }

  /** They stay as they are for as long as they can, so that a lock can be pressed while the map moves. @param {Label[]} labels @param {Set<string>} locked */
  update(labels, locked) {
    const now = JSON.stringify(labels);
    if (now !== this.drawn) {
      this.drawn = now;
      this.named = new Map(labels.map((label) => [label.project, this.draw(label)]));
      this.element.replaceChildren(...[...this.named.values()].map(({ whole }) => whole));
      for (const { place } of this.named.values()) place();
    }
    for (const [project, name] of this.named) name.lock(locked.has(project));
  }

  /** The lock shows while you point at the project, or at work in it. @param {string | null} project */
  pointAt(project) {
    for (const [name, { whole }] of this.named) whole.classList.toggle("near", name === project);
  }

  /** @param {Label} label @returns {Name} */
  draw({ project, x, y, side }) {
    const text = svg("text", { y, "text-anchor": side }, ...twoLines(projectName(project)).map((part, n) => svg("tspan", { x, dy: n * LINE }, part)));
    const bow = svg("path");
    const lock = svg("g", { class: "lock", role: "button", tabindex: 0 }, svg("rect", { x: -7, y: -7, width: 34, height: 34, rx: 8 }), svg("g", { transform: "scale(.84)" }, svg("path", { class: "body", d: "M6 11h12v9H6Z" }), bow));
    const area = svg("rect");
    const whole = svg("g", { class: "named" }, area, svg("a", { href: `#/memories?project=${encodeURIComponent(project)}`, class: "project" }, text), lock);
    let [locked, near] = [false, false];
    const tell = () => near && this.explain(lock, locked, lockWords(project, locked));
    const press = async () => {
      await setLock(project, !locked, this.refresh);
      tell();
    };
    lock.addEventListener("click", (event) => {
      event.stopPropagation(); // the work behind it stays closed
      void press();
    });
    lock.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      event.preventDefault();
      void press();
    });
    for (const start of ["pointerenter", "focus"]) lock.addEventListener(start, () => ((near = true), tell()));
    for (const end of ["pointerleave", "blur"]) lock.addEventListener(end, () => ((near = false), this.explain(null, locked, "")));
    return {
      whole,
      /** Beside the name, on the side away from the map. */
      place: () => {
        const box = text.getBBox();
        const left = side === "end" ? box.x - 27 : box.x + box.width + 7;
        lock.setAttribute("transform", `translate(${left} ${y - 16})`);
        const [from, to] = [Math.min(box.x, left) - 6, Math.max(box.x + box.width, left + 20) + 6];
        for (const [name, value] of Object.entries({ x: from, y: box.y - 6, width: to - from, height: box.height + 12 })) area.setAttribute(name, String(value));
      },
      lock: (now) => {
        locked = now;
        lock.classList.toggle("shut", locked);
        lock.setAttribute("aria-pressed", String(locked));
        lock.setAttribute("aria-label", lockWords(project, locked));
        bow.setAttribute("d", locked ? SHUT : OPEN);
      },
    };
  }
}

/** A long name is broken at its last dash. @param {string} name @returns {string[]} */
function twoLines(name) {
  const dash = Math.max(name.lastIndexOf("-"), name.lastIndexOf("_"));
  return name.length > 18 && dash > 0 ? [name.slice(0, dash + 1), name.slice(dash + 1)] : [name];
}
