/** The map of everything you worked on. You can come closer, point at work, stand in front of it, and walk on from there. */

import { counted, day, el, icon, projectName, svg } from "./dom.js";
import { keepAnchors, readAnchors } from "./anchors.js";
import { aroundFile, aroundWork } from "./around.js";
import { backbone } from "./backbone.js";
import { WHOLE, between, closer, moved, onto, resized, seen } from "./camera.js";
import { gestures } from "./gestures.js";
import { giveHues, keepHues, readHues } from "./grounds.js";
import { layOut } from "./islands.js";
import { lens } from "./lens.js";
import { lockWords, setLock } from "./locks.js";
import { allWork } from "./overview.js";
import { aroundOneFile, aroundOneWork } from "./pictures.js";
import { isAtWork } from "./questions.js";
import { Ties } from "./ties.js";
import { MINE } from "./whose.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./islands.js").Place} Place */
/** @typedef {import("./camera.js").Camera} Camera */
/** @typedef {{ id: string | null, file: string }} Standing in front of a piece of work, a file, or neither */

const REACH = 16; // how close the pointer has to come to a dot
const UNDER = 60; // the tip may hang over the edge this far, as there is only the legend
const WALK = 380; // milliseconds
const NUDGE = 150; // for one step of the wheel
const RESTS = 130; // after which a drag has come to rest, and names find their new places
const FURTHER = 1.8; // how much closer you come when you press an island you are at already
const STILL = matchMedia("(prefers-reduced-motion: reduce)");
const LEGEND = /** @type {const} */ ([["active", "Active"], ["recent", "Recent"], ["archive", "Archive"], ["here", "An agent at work"], ["here idle", "An agent, your turn"]]);

export class MemoryMap {
  /** @param {() => Promise<void>} readTeam reads again what is locked @param {import("./whose.js").Whose} whose */
  constructor(readTeam, whose = MINE) {
    this.whose = whose;
    this.readTeam = readTeam;
    /** @type {Set<string>} */
    this.locked = new Set();
    this.over = ""; // the project whose island the pointer is on
    this.lock = ""; // the project whose lock the pointer is on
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
    /** The colour of each island. @type {import("./grounds.js").Hues} */
    this.hues = new Map();
    /** The lines that are there from afar as well. @type {Set<import("./types").WorkTie>} */
    this.backbone = new Set();
    /** From where you see it, and from where you will when you have arrived. @type {Camera} */
    this.camera = WHOLE;
    /** @type {Camera} */
    this.aim = WHOLE;
    /** @type {Map<string, import("./labels.js").Label>} */
    this.names = new Map();
    this.resting = 0;
    this.picture = svg("svg", {
      role: "img", class: "picture", "aria-label": whose.mine ? "Map of your work. Everything on it can also be reached with the search and the lists beside it, and the locks are under Team too." : `Map of the work of ${whose.name}. Everything on it can also be reached with the search and the lists beside it.`,
      pointermove: (event) => this.point(/** @type {PointerEvent} */ (event)), pointerleave: () => this.away(),
      click: (event) => this.press(/** @type {PointerEvent} */ (event)),
    });
    this.tip = el("div", { class: "tip", hidden: true });
    this.lens = lens(this);
    this.stage = el("div", { class: "stage" }, this.picture, this.tip, this.lens.element);
    gestures(this.stage, { isClose: () => this.isClose, canZoom: () => this.canZoom, closer: (times, at) => this.closer(times, at), move: (x, y) => this.move(x, y) });
    this.legend = el("div", { class: "legend" }, ...LEGEND.map(([dot, name]) => el("span", {}, el("i", { class: `dot ${dot}` }), whose.mine || dot !== "here idle" ? name : "An agent, their turn")), whose.mine && el("span", {}, icon("lock"), "Locked, only for you"));
    let was = this.size;
    new ResizeObserver(() => {
      if (was.width && this.size.width) this.aim = this.camera = resized(this.aim, was, this.size);
      was = this.size;
      this.walk(0);
    }).observe(this.stage);
  }

  /** @param {State} state */
  update({ work, tied, agents: own, team }) {
    // Your agent that answers somebody else is on the map too, at the work it was given.
    const agents = [...own, ...team.busy.filter(isAtWork).map(({ thread }) => ({ thread, working: true }))];
    this.locked = new Set(team.projects.filter(({ locked }) => locked).map(({ path }) => path));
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
    if (found && this.isClose) this.whole(); // or it could be where you do not see it
    else this.draw();
  }

  get size() {
    return { width: this.stage.clientWidth, height: this.stage.clientHeight };
  }

  /** Which part of the map the window shows. */
  get inSight() {
    const { top, height } = this.stage.getBoundingClientRect();
    const [from, to] = [Math.max(0, -top), Math.min(height, innerHeight - top)];
    return to - from > height / 4 ? { top: from, bottom: to } : { top: 0, bottom: height };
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
      this.islands = { key, made: layOut([...this.threads.values()], this.ties.all, width, height, readAnchors(width, height, this.whose)) };
      const { islands, places, anchors } = this.islands.made;
      this.hues = giveHues(islands, places, readHues(this.whose));
      this.backbone = backbone(this.ties.all, this.threads);
      if (this.threads.size) keepAnchors(width, height, anchors, this.whose), keepHues(this.hues, this.whose);
    }
    return this.islands.made;
  }

  get isClose() {
    return this.aim.close > 1;
  }

  /** In front of something you see what belongs to it, and that is all there is to see. */
  get canZoom() {
    return this.threads.size > 0 && this.surroundings === null;
  }

  /** @param {number} times @param {import("./camera.js").Point} [at] stays where it is, or else the middle does */
  closer(times, at) {
    const { width, height } = this.size;
    this.look(closer(this.aim, times, at ?? { x: width / 2, y: height / 2 }, this.size), at ? NUDGE : WALK);
  }

  whole() {
    this.look(WHOLE);
  }

  /** Go to an island, or closer to where you point if you are there already. @param {string} project @param {import("./camera.js").Point} at */
  enter(project, at) {
    const { islands, places } = this.layOut();
    const to = onto(islands.filter((island) => island.project === project).flatMap(({ ids }) => ids.flatMap((id) => places.get(id) ?? [])), this.size, this.inSight);
    const there = Math.abs(to.close - this.aim.close) < 0.01 && Math.hypot(to.x - this.aim.x, to.y - this.aim.y) < 2;
    this.look(there ? closer(this.aim, FURTHER, at, this.size) : to);
  }

  /** @param {Camera} aim @param {number} [time] */
  look(aim, time) {
    this.aim = aim;
    this.show(null);
    this.walk(time);
  }

  /** The map goes along with your hand. @param {number} x @param {number} y */
  move(x, y) {
    cancelAnimationFrame(this.walking);
    clearTimeout(this.resting);
    this.show(null);
    this.aim = this.camera = moved(this.aim, x, y, this.size);
    this.places = this.fromHere(this.camera);
    this.moving = true;
    this.draw();
    this.resting = setTimeout(() => this.walk(0), RESTS);
  }

  /** Where all work is on the page. @param {Camera} camera @returns {Map<string, Place>} */
  fromHere(camera) {
    return new Map([...this.layOut().places].map(([id, place]) => [id, seen(camera, place)]));
  }

  /** Everything walks to its place, so that you do not lose sight of it. @param {number} [time] in milliseconds */
  walk(time = WALK) {
    cancelAnimationFrame(this.walking);
    clearTimeout(this.resting);
    if (!this.size.width) return; // not on the page yet
    this.layOut();
    const around = this.surroundings;
    const [was, aim] = [this.camera, around ? WHOLE : this.aim];
    const to = around?.places ?? this.fromHere(aim);
    const from = this.places;
    this.stage.classList.toggle("close", aim.close > 1);
    this.lens.update(aim.close, this.canZoom);
    const same = to.size === from.size && [...to].every(([id, { x, y }]) => from.get(id)?.x === x && from.get(id)?.y === y);
    const still = time === 0 || same || STILL.matches || from.size === 0;
    const start = performance.now();
    const step = (/** @type {number} */ now) => {
      const share = still ? 1 : Math.min(1, Math.max(0, now - start) / time);
      const eased = 1 - (1 - share) ** 3;
      this.places = share === 1 ? to : new Map([...to].map(([id, place]) => {
        const old = from.get(id) ?? place;
        const between = (/** @type {"x" | "y" | "r"} */ name) => old[name] + (place[name] - old[name]) * eased;
        return [id, { ...place, x: between("x"), y: between("y"), r: between("r") }];
      }));
      this.camera = between(was, aim, eased);
      this.moving = share < 1;
      this.draw();
      if (this.moving) this.walking = requestAnimationFrame(step);
    };
    if (still) step(start);
    else this.walking = requestAnimationFrame(step);
  }

  draw() {
    const { width, height } = this.size;
    if (!width) return;
    const { id, file } = this.standing;
    const scene = { threads: this.threads, ties: this.ties, agents: this.agents, width, height, pointed: this.pointed, tip: this.tipBox, moving: this.moving, locked: this.locked, over: this.over, hues: this.hues, whose: this.whose, lens: this.lens.box(this.stage) };
    const around = this.surroundings;
    this.picture.setAttribute("viewBox", `0 0 ${width} ${height}`);
    // While it walks, each dot knows how far it is, and the surroundings know what it is.
    const spots = new Map([...(around?.places ?? [])].map(([one, spot]) => [one, { ...spot, ...this.places.get(one) }]));
    if (!around) {
      const { marks, names } = allWork(scene, this.places, { islands: this.layOut().islands, camera: this.camera, backbone: this.backbone, found: this.found, project: this.project, names: this.names });
      this.names = names;
      this.picture.replaceChildren(...marks);
      return;
    }
    this.names = new Map();
    this.picture.replaceChildren(...(id !== null && this.threads.has(id) ? aroundOneWork(scene, spots, around.lines, id) : aroundOneFile(scene, spots, file)));
  }

  /** @param {PointerEvent} event */
  point(event) {
    if (this.stage.classList.contains("held")) return;
    const nearest = this.onLink(event) || under(event, "data-project") ? null : this.nearest(event);
    const project = under(event, "data-project");
    const over = under(event, "data-island") || (this.threads.get(nearest ?? "")?.project ?? "");
    if (project !== this.project || over !== this.over) ([this.project, this.over] = [project, over]), this.draw();
    const lock = under(event, "data-lock");
    this.picture.classList.toggle("can-enter", over !== "" && nearest === null && !this.onLink(event));
    this.show(nearest);
    if (lock !== this.lock) (this.lock = lock), this.explain();
  }

  away() {
    [this.over, this.project, this.lock] = ["", "", ""];
    this.show(null);
    this.explain();
  }

  /** Say what the lock means that the pointer is on. */
  explain() {
    const lock = this.lock && this.picture.querySelector(`[data-lock="${CSS.escape(this.lock)}"]`);
    if (lock) {
      const locked = this.locked.has(this.lock);
      this.tip.replaceChildren(el("strong", {}, locked ? "Only you" : "Open to your group"), el("span", {}, lockWords(this.lock, locked)));
      this.tip.hidden = false;
      const [frame, at] = [this.stage.getBoundingClientRect(), lock.getBoundingClientRect()];
      this.tipBox = this.putTip(at.x + at.width / 2 - frame.x, at.y - frame.y, at.height, false);
    } else if (this.pointed === null) [this.tip.hidden, this.tipBox] = [true, null];
    this.draw();
  }

  /** @param {string} project */
  async turnLock(project) {
    await setLock(project, !this.locked.has(project), this.readTeam);
    if (this.lock === project) this.explain();
  }

  /** @param {PointerEvent} event */
  press(event) {
    const lock = under(event, "data-lock");
    if (lock) return void this.turnLock(lock);
    if (this.onLink(event)) return;
    const id = under(event, "data-project") ? null : this.nearest(event);
    if (id !== null) {
      if (id !== this.standing.id) location.hash = `${this.whose.map}/${id}`;
      return;
    }
    const [project, box] = [under(event, "data-island"), this.stage.getBoundingClientRect()];
    if (project) this.enter(project, { x: event.clientX - box.x, y: event.clientY - box.y });
  }

  /** @param {PointerEvent} event */
  onLink(event) {
    return event.target instanceof Element && event.target.closest("a, .lock") !== null;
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
    const [h, away] = [this.tip.offsetHeight, place.r + 12];
    const above = this.ties.of(thread.id).filter(({ id }) => (this.places.get(id)?.y ?? place.y) < place.y).length;
    return this.putTip(place.x, place.y - away, 2 * away, above > others / 2 && place.y + away + h < this.size.height + UNDER);
  }

  /** Above something, or below it if there is no room or that is better. @param {number} x its middle @param {number} top @param {number} high @param {boolean} below */
  putTip(x, top, high, below) {
    const [w, h] = [this.tip.offsetWidth, this.tip.offsetHeight];
    const box = { x: Math.max(0, Math.min(x - w / 2, this.size.width - w)), y: below || top - h < 0 ? top + high : top - h, w, h };
    this.tip.style.translate = `${box.x}px ${box.y}px`;
    return box;
  }
}

/**
 * What the pointer is on. The map may have been drawn again since the button went down, so what counts is what is
 * there now. @param {PointerEvent} event @param {"data-project" | "data-island" | "data-lock"} name
 */
function under(event, name) {
  return document.elementFromPoint(event.clientX, event.clientY)?.closest(`[${name}]`)?.getAttribute(name) ?? "";
}
