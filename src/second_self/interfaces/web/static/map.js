/** The map of everything you worked on. You can point at work, stand in front of it, and walk on from there. */

import { counted, day, el, projectName, svg } from "./dom.js";
import { keepAnchors, readAnchors } from "./anchors.js";
import { aroundFile, aroundWork } from "./around.js";
import { layOut } from "./islands.js";
import { allWork, aroundOneFile, aroundOneWork } from "./pictures.js";
import { Ties } from "./ties.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./islands.js").Place} Place */
/** @typedef {{ id: string | null, file: string }} Standing in front of a piece of work, a file, or neither */

const REACH = 16; // how close the pointer has to come to a dot
const UNDER = 60; // the tip may hang over the edge this far, as there is only the legend
const WALK = 380; // milliseconds
const STILL = matchMedia("(prefers-reduced-motion: reduce)");
const LEGEND = /** @type {const} */ ([["active", "Active"], ["recent", "Recent"], ["archive", "Archive"], ["here", "An agent at work"], ["here idle", "An agent, your turn"]]);

export class MemoryMap {
  constructor() {
    /** @type {Map<string, ThreadSummary>} */
    this.threads = new Map();
    this.ties = new Ties({ ties: [], files: [] });
    /** @type {Map<string, boolean>} */
    this.agents = new Map();
    /** @type {Standing} */
    this.standing = { id: null, file: "" };
    /** @type {Set<string> | null} */
    this.found = null;
    /** @type {string | null} */
    this.pointed = null;
    this.project = "";
    /** @type {import("./islands.js").Box | null} */
    this.tipBox = null;
    /** Where everything is at this moment. @type {Map<string, Place>} */
    this.places = new Map();
    this.walking = 0;
    this.moving = false;
    /** @type {{ key: string, made: ReturnType<typeof layOut> } | null} */
    this.islands = null;
    this.picture = svg("svg", {
      role: "img", class: "picture", "aria-label": "Map of your work. Everything on it can also be reached with the search and the lists beside it.",
      pointermove: (event) => this.point(/** @type {PointerEvent} */ (event)), pointerleave: () => this.show(null),
      click: (event) => this.press(/** @type {PointerEvent} */ (event)),
    });
    this.tip = el("div", { class: "tip", hidden: true });
    this.stage = el("div", { class: "stage" }, this.picture, this.tip);
    this.legend = el("div", { class: "legend" }, ...LEGEND.map(([dot, name]) => el("span", {}, el("i", { class: `dot ${dot}` }), name)));
    new ResizeObserver(() => this.walk(true)).observe(this.stage);
  }

  /** @param {State} state */
  update({ work, tied, agents }) {
    this.threads = new Map(work.threads.map((thread) => [thread.id, thread]));
    if (this.ties.all !== tied.ties) this.ties = new Ties(tied);
    this.agents = new Map();
    for (const { thread, working } of agents) if (thread) this.agents.set(thread, working || this.agents.get(thread) === true);
    this.walk();
  }

  /** @param {Standing} standing */
  stand(standing) {
    this.standing = standing;
    this.show(null);
    this.walk();
  }

  /** What is being looked for stays clear, and the rest pales. @param {Set<string> | null} found */
  find(found) {
    this.found = found;
    this.draw();
  }

  get size() {
    return { width: this.stage.clientWidth, height: this.stage.clientHeight };
  }

  /** How many more used the same files than there was room for. */
  get left() {
    return this.surroundings?.left ?? 0;
  }

  /** What is around the work or the file you are in front of, if you are in front of one. */
  get surroundings() {
    const { width, height } = this.size;
    const { id, file } = this.standing;
    if (id !== null && this.threads.has(id)) return aroundWork(id, this.threads, this.ties, width, height);
    const users = this.ties.users.get(file);
    return users ? aroundFile(users, this.threads, width, height) : null;
  }

  /** Working out the islands takes a moment, so that is only done when there is something new on them. */
  layOut() {
    const { width, height } = this.size;
    const key = [width, height, ...[...this.threads.keys()].sort(), ...this.ties.all.map(({ one, other }) => one + other)].join();
    if (this.islands?.key !== key) {
      this.islands = { key, made: layOut([...this.threads.values()], this.ties.all, width, height, readAnchors(width, height)) };
      if (this.threads.size) keepAnchors(width, height, this.islands.made.anchors);
    }
    return this.islands.made;
  }

  /** Everything walks to its place, so that you do not lose sight of it. @param {boolean} [atOnce] */
  walk(atOnce) {
    cancelAnimationFrame(this.walking);
    if (!this.size.width) return; // not on the page yet
    const to = this.surroundings?.places ?? this.layOut().places;
    const from = this.places;
    const same = to.size === from.size && [...to].every(([id, { x, y }]) => from.get(id)?.x === x && from.get(id)?.y === y);
    const start = performance.now();
    const step = (/** @type {number} */ now) => {
      const share = atOnce || same || STILL.matches || from.size === 0 ? 1 : Math.min(1, Math.max(0, now - start) / WALK);
      const eased = 1 - (1 - share) ** 3;
      this.places = share === 1 ? to : new Map([...to].map(([id, place]) => {
        const old = from.get(id) ?? place;
        const between = (/** @type {"x" | "y" | "r"} */ name) => old[name] + (place[name] - old[name]) * eased;
        return [id, { ...place, x: between("x"), y: between("y"), r: between("r") }];
      }));
      this.moving = share < 1;
      this.draw();
      if (this.moving) this.walking = requestAnimationFrame(step);
    };
    step(start);
  }

  draw() {
    const { width, height } = this.size;
    if (!width) return;
    const { id, file } = this.standing;
    const scene = { threads: this.threads, ties: this.ties, agents: this.agents, width, height, pointed: this.pointed, tip: this.tipBox, moving: this.moving };
    const around = this.surroundings;
    this.picture.setAttribute("viewBox", `0 0 ${width} ${height}`);
    // While it walks, each dot knows how far it is, and the surroundings know what it is.
    const spots = new Map([...(around?.places ?? [])].map(([one, spot]) => [one, { ...spot, ...this.places.get(one) }]));
    this.picture.replaceChildren(...(!around ? allWork(scene, this.places, this.layOut().islands, this.found, this.project)
      : id !== null && this.threads.has(id) ? aroundOneWork(scene, spots, around.lines, id) : aroundOneFile(scene, spots, file)));
  }

  /** @param {PointerEvent} event */
  point(event) {
    const project = event.target instanceof Element ? event.target.closest("[data-project]")?.getAttribute("data-project") ?? "" : "";
    if (project !== this.project) (this.project = project), this.draw();
    this.show(this.onLink(event) ? null : this.nearest(event));
  }

  /** @param {PointerEvent} event */
  press(event) {
    if (this.onLink(event)) return;
    const id = this.nearest(event);
    if (id !== null && id !== this.standing.id) location.hash = `#/now/${id}`;
  }

  /** @param {PointerEvent} event */
  onLink(event) {
    return event.target instanceof Element && event.target.closest("a") !== null;
  }

  /** @param {PointerEvent} event @returns {string | null} the nearest work, if any is near */
  nearest(event) {
    const box = this.picture.getBoundingClientRect();
    const [x, y] = [event.clientX - box.x, event.clientY - box.y];
    let [nearest, least] = [/** @type {string | null} */ (null), REACH];
    for (const [id, place] of this.places) {
      const away = Math.hypot(place.x - x, place.y - y) - place.r;
      if (away < least) [nearest, least] = [id, away];
    }
    return nearest;
  }

  /** Point one out, here or from a list elsewhere on the page. @param {string | null} id */
  show(id) {
    const place = id === null ? undefined : this.places.get(id);
    const pointed = place ? id : null;
    if (pointed === this.pointed) return;
    this.pointed = pointed;
    const thread = this.threads.get(pointed ?? "");
    this.tip.hidden = !place || !thread;
    this.picture.classList.toggle("can-open", Boolean(place) && pointed !== this.standing.id);
    this.tipBox = place && thread ? this.tell(thread, place) : null;
    this.draw();
  }

  /** Say what the pointer is on, on the side where less of what belongs to it is. @param {ThreadSummary} thread @param {Place} place */
  tell(thread, place) {
    const others = this.ties.of(thread.id).length;
    this.tip.replaceChildren(
      el("strong", {}, thread.name),
      el("span", {}, `${projectName(thread.project)}, ${counted(thread.messages, "message")}, ${thread.quiet_for ? day(thread.last_at) : "now"}`),
      el("span", {}, others ? `Shares files with ${counted(others, "other")}` : "Shares no files with other work"));
    const [w, h, away] = [this.tip.offsetWidth, this.tip.offsetHeight, place.r + 12];
    const { width, height } = this.size;
    const above = this.ties.of(thread.id).filter(({ id }) => (this.places.get(id)?.y ?? place.y) < place.y).length;
    const below = place.y - away - h < 0 || (above > others / 2 && place.y + away + h < height + UNDER);
    const box = { x: Math.max(0, Math.min(place.x - w / 2, width - w)), y: below ? place.y + away : place.y - away - h, w, h };
    this.tip.style.translate = `${box.x}px ${box.y}px`;
    return box;
  }
}
