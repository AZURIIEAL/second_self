/** Draw the map of everything you worked on, with the running agents on it. */

import { counted, day, el, icon, projectName, svg } from "./dom.js";
import { EDGE, layOut } from "./layout.js";
import { ProjectNames } from "./names.js";
import { isAtWork } from "./questions.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./layout.js").Dot} Dot */

const WIDTH = 470; // from the middle to the side, with room for the names
const HEIGHT = 312;
const NARROW = matchMedia("(max-width: 820px)"); // no room for names: a tap still tells them
const REACH = 22; // how close the pointer has to come to a dot
const LAYERS = /** @type {const} */ ([["active", "Active"], ["recent", "Recent"], ["archive", "Archive"]]);

export class MemoryMap {
  /** @param {() => Promise<void>} refresh reads again what is locked */
  constructor(refresh) {
    this.names = new ProjectNames(refresh, (lock, locked, words) => this.explain(lock, locked, words));
    this.explaining = false; // the tip is about a lock, and not about work
    /** @type {Dot[]} */
    this.dots = [];
    this.width = WIDTH;
    /** @type {Map<string, SVGGElement>} */
    this.drawn = new Map();
    this.back = svg("g");
    this.front = svg("g");
    this.agents = svg("g");
    this.picture = svg(
      "svg",
      { role: "group", "aria-label": "Map of your work. The same work is listed under Memories.",
        pointermove: (event) => this.point(/** @type {PointerEvent} */ (event)), pointerleave: () => this.show(null),
        click: (event) => this.open(/** @type {PointerEvent} */ (event)) },
      this.back, this.front, this.agents, this.names.element,
    );
    this.tip = el("div", { class: "tip", hidden: true });
    const legend = LAYERS.map(([layer, name]) => el("span", {}, el("i", { class: `dot ${layer}` }), name));
    const agents = [el("span", {}, el("i", { class: "dot here" }), "An agent at work"), el("span", {}, el("i", { class: "dot here idle" }), "An agent, your turn")];
    this.element = el("div", { class: "map" }, this.picture, this.tip, el("div", { class: "legend" }, ...legend, ...agents, el("span", {}, icon("lock"), "Locked, only for you")));
  }

  /** @param {State} state */
  update({ work, agents: own, team }) {
    // Your agent that answers somebody else is on the map too, at the work it was given.
    const agents = [...own, ...team.busy.filter(isAtWork).map(({ thread }) => ({ thread, working: true }))];
    const { dots, labels, rings } = layOut(work.threads);
    this.dots = dots;
    this.width = NARROW.matches ? EDGE + 14 : WIDTH;
    this.picture.setAttribute("viewBox", `${-this.width} ${-HEIGHT} ${2 * this.width} ${2 * HEIGHT}`);
    this.back.replaceChildren(
      svg("circle", { r: EDGE + 8, class: "ring edge" }),
      ...rings.flatMap(({ messages, radius }) => [
        svg("circle", { r: radius, class: "ring" }),
        svg("text", { y: -radius + 4, class: "scale", "text-anchor": "middle" }, String(messages)),
      ]),
      ...(rings.length ? [svg("text", { y: -EDGE - 18, class: "scale", "text-anchor": "middle" }, "messages ago")] : []),
    );
    this.names.update(NARROW.matches ? [] : labels, new Set(team.projects.filter(({ locked }) => locked).map(({ path }) => path)));
    const there = new Set(dots.map((dot) => dot.thread.id));
    for (const [id, mark] of this.drawn) if (!there.has(id)) this.drawn.delete(id), mark.remove();
    for (const dot of dots) this.draw(dot);
    this.agents.replaceChildren(...agents.flatMap((agent) => {
      const dot = dots.find(({ thread }) => thread.id === agent.thread);
      if (!dot) return [];
      const r = dot.size + 7;
      const rings = agent.working ? ["seat", "ring", "wave"] : ["open"];
      return [svg("g", { class: "agent", transform: `translate(${dot.x} ${dot.y})` }, ...rings.map((name) => svg("circle", { r, class: name })))];
    }));
  }

  /** Dots keep their element, so that they drift outwards instead of jumping. @param {Dot} dot */
  draw({ thread, x, y, size }) {
    let mark = this.drawn.get(thread.id);
    if (!mark) {
      mark = svg("g", {}, svg("circle"));
      this.drawn.set(thread.id, mark);
      this.front.append(mark);
    }
    mark.setAttribute("class", `memory ${thread.layer}`);
    mark.style.transform = `translate(${x}px, ${y}px)`;
    mark.firstElementChild?.setAttribute("r", String(size));
  }

  /** @param {PointerEvent} event @returns {Dot | null} the nearest dot, if one is near */
  nearest(event) {
    const matrix = this.picture.getScreenCTM();
    if (!matrix) return null;
    const { x, y } = new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix.inverse());
    const away = (/** @type {Dot} */ dot) => Math.hypot(dot.x - x, dot.y - y) - dot.size;
    const [first] = [...this.dots].sort((a, b) => away(a) - away(b));
    return first && away(first) < REACH ? first : null;
  }

  /** @param {PointerEvent} event */
  point(event) {
    this.show(this.nearest(event)?.thread.id ?? null);
  }

  /** @param {PointerEvent} event */
  open(event) {
    const dot = this.nearest(event);
    if (dot && !(event.target instanceof Element && event.target.closest(".named"))) location.hash = `#/memories/${dot.thread.id}`;
  }

  /** Point one out, here or from a list elsewhere on the page. @param {string | null} id */
  show(id) {
    for (const [other, mark] of this.drawn) mark.classList.toggle("shown", other === id);
    const dot = this.dots.find(({ thread }) => thread.id === id);
    this.names.pointAt(dot?.thread.project ?? null);
    if (!dot && this.explaining) return;
    this.explaining = false;
    const matrix = this.picture.getScreenCTM();
    this.tip.hidden = !dot;
    this.picture.classList.toggle("can-open", Boolean(dot));
    if (!dot || !matrix) return;
    const { thread } = dot;
    const when = thread.quiet_for ? `${counted(thread.quiet_for, "message")} ago, ${day(thread.last_at)}` : "You are on this now";
    this.tip.replaceChildren(el("strong", {}, thread.name), el("span", {}, `${projectName(thread.project)}, ${counted(thread.messages, "message")}`), el("span", {}, when));
    const at = new DOMPoint(dot.x, dot.y).matrixTransform(matrix);
    this.placeTip(at.x, at.y, (dot.size + 10) * matrix.a, dot.y < -150);
  }

  /** Say what a lock means while it is pointed at. @param {Element | null} lock @param {boolean} locked @param {string} words */
  explain(lock, locked, words) {
    this.explaining = lock !== null;
    this.tip.hidden = lock === null;
    if (!lock) return;
    this.tip.replaceChildren(el("strong", {}, locked ? "Only you" : "Open to your group"), el("span", {}, words));
    const { left, width, top } = lock.getBoundingClientRect();
    this.placeTip(left + width / 2, top, 6, false);
  }

  /** @param {number} x in the window @param {number} y @param {number} away @param {boolean} below */
  placeTip(x, y, away, below) {
    const frame = this.element.getBoundingClientRect();
    this.tip.style.left = `${Math.min(Math.max(x - frame.left, 130), frame.width - 130)}px`;
    this.tip.style.top = `${y - frame.top}px`;
    this.tip.style.setProperty("--away", `${away}px`);
    this.tip.classList.toggle("below", below);
  }
}
