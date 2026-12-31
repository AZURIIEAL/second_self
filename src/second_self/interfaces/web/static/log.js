/** Everything that was asked, told and changed between you and your group. It is read again while it is on show. */

import { counted, el, icon, say } from "./dom.js";
import { Kept } from "./kept.js";
import { isAtWork, keyOf, logRow } from "./questions.js";
import { ask } from "./server.js";

/** @typedef {import("./types").LogLine} LogLine */
/** @typedef {import("./types").LogPage} LogPage */

const PARTS = /** @type {const} */ ([["all", "Everything"], ["in", "They asked"], ["out", "You asked"], ["needs", "Needs you"]]);
const DAY = 86400000; // milliseconds

export class TeamLog {
  /** @param {() => Promise<void>} refresh reads again what the other parts of the page show */
  constructor(refresh) {
    this.refresh = async () => void (await Promise.all([refresh(), this.read()]));
    this.waiting = 0;
    /** @type {typeof PARTS[number][0]} */
    this.part = "all";
    this.person = "";
    /** @type {LogLine[]} */
    this.lines = [];
    this.more = false;
    this.older = false; // lines from before the first page are on show too
    this.asked = 0; // only what was asked last counts, whatever comes back first
    this.starts = 0;
    /** @type {Set<string>} */
    this.opened = new Set();
    this.search = el("input", { type: "search", placeholder: "Find in the log", "aria-label": "Find in the log" });
    let pause = 0;
    this.search.addEventListener("input", () => {
      clearTimeout(pause);
      pause = setTimeout(() => this.startOver(), 200);
    });
    this.tabs = el("div", { class: "tabs", role: "group", "aria-label": "Show" });
    this.about = el("p", { class: "hint" });
    this.list = el("ol", { class: "log" });
    this.rows = new Kept(this.list);
    this.next = el("button", { type: "button", class: "more", hidden: true, click: () => void this.readOlder() }, "Show older ones");
    this.element = el("section", { class: "history" }, el("h2", {}, "Log"), this.about, el("div", { class: "filters" }, this.tabs, el("label", { class: "search" }, icon("search"), this.search)), this.list, this.next);
  }

  /** @param {string} person only what was asked by, or of, this one. Empty for everybody. */
  only(person) {
    this.person = person;
    this.startOver();
  }

  /** @param {number} waiting how many questions need the developer */
  update(waiting) {
    this.waiting = waiting;
    this.draw();
    void this.read().catch(say);
  }

  startOver() {
    [this.older, this.lines] = [false, []];
    this.starts++;
    void this.read().catch(say);
  }

  given() {
    return { part: this.part, person: this.person, words: this.search.value.trim() };
  }

  async read() {
    const now = ++this.asked;
    const found = /** @type {LogPage} */ (await ask("log", this.given()));
    if (now !== this.asked) return;
    const last = found.lines.at(-1);
    const before = found.more && last ? this.lines.filter((line) => line.at < last.at) : [];
    this.lines = [...found.lines, ...before];
    if (!this.older) this.more = found.more;
    this.draw();
  }

  async readOlder() {
    const [last, start] = [this.lines.at(-1), this.starts];
    if (!last) return;
    try {
      const found = /** @type {LogPage} */ (await ask("log", { ...this.given(), before: String(last.at) }));
      if (start !== this.starts) return; // something else is looked for by now
      const end = this.lines.at(-1)?.at ?? Infinity;
      this.lines = [...this.lines, ...found.lines.filter(({ at }) => at < end)];
      [this.older, this.more] = [true, found.more];
      this.draw();
    } catch (error) {
      say(error);
    }
  }

  draw() {
    this.about.textContent = this.person ? `Only what was asked by ${this.person}, or of them.` : "Every question, what was told, and who looked at your work. It stays on this computer.";
    if (this.tabs.childElementCount === 0) {
      this.tabs.append(...PARTS.map(([part, name]) => el("button", { type: "button", "data-part": part, "data-name": name, click: () => {
        this.part = part;
        this.startOver();
      } }, name)));
    }
    for (const tab of /** @type {HTMLCollectionOf<HTMLElement>} */ (this.tabs.children)) {
      const { part, name = "" } = tab.dataset;
      tab.setAttribute("aria-pressed", String(part === this.part));
      tab.textContent = part === "needs" && this.waiting ? `${name} (${this.waiting})` : name;
    }
    let day = "";
    /** @type {import("./kept.js").Item[]} */
    const items = [];
    for (const line of this.lines) {
      const [on, key] = [dayName(line.at), keyOf(line)];
      if (on !== day) items.push([`day ${on}`, on, () => el("li", { class: "day" }, el("h3", {}, on))]);
      day = on;
      items.push([key, line, () => logRow(line, this.opened.has(key) || isAtWork(line), (open) => (open ? this.opened.add(key) : this.opened.delete(key)), this.refresh)]);
    }
    if (items.length === 0) items.push(["nothing", this.nothing(), () => el("li", { class: "hint nothing" }, this.nothing())]);
    this.rows.show(items);
    this.next.hidden = !this.more;
  }

  nothing() {
    if (this.search.value.trim()) return "Nothing in the log has these words.";
    if (this.part === "needs") return "Nothing needs you.";
    return this.person ? "Nothing was asked yet." : "Nothing happened yet. Every question will show up here.";
  }
}

/** @param {number} seconds since 1970 */
function dayName(seconds) {
  const [at, day] = [new Date(seconds * 1000), (/** @type {number} */ when) => new Date(when).toDateString()];
  if (at.toDateString() === day(Date.now())) return "Today";
  if (at.toDateString() === day(Date.now() - DAY)) return "Yesterday";
  const year = at.getFullYear() === new Date().getFullYear() ? undefined : "numeric";
  return at.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year });
}

/** @param {number} times */
export const often = (times) => (times === 0 ? "Has not asked you anything" : times === 1 ? "Asked you once" : `Asked you ${counted(times, "time")}`);
