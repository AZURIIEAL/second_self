/** Everything that is remembered: find a piece of work, and read what was said and done. */

import { ago, clock, counted, day, editInPlace, el, icon, projectName, say } from "./dom.js";
import { markdown } from "./markdown.js";
import { continueSession } from "./chat.js";
import { ask, change } from "./server.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").ThreadDetail} ThreadDetail */
/** @typedef {import("./types").FoundWork} FoundWork */

const NAMES = { active: "Active", recent: "Recent", archive: "Archive" };
const LAYERS = [["", "All"], ...Object.entries(NAMES)];

/** @param {() => Promise<void>} refresh @returns {import("./types").View} */
export function memoriesView(refresh) {
  /** @type {string | null} the id of the work to show */
  let open = null;
  let project = "";
  let layer = "";
  /** @type {FoundWork[] | null} */
  let found = null;
  /** @type {State | null} */
  let state = null;
  let shown = "";
  let reading = "";
  let asking = 0;

  const search = el("input", { type: "search", placeholder: "Search what you did", "aria-label": "Search what you did", input: () => void look() });
  const projects = el("select", { "aria-label": "Project", change: () => ((project = projects.value), list()) });
  const layers = el("div", { class: "tabs" }, ...LAYERS.map(([value = "", name]) =>
    el("button", { type: "button", "aria-pressed": String(value === layer), click: (event) => {
      layer = value;
      for (const tab of layers.children) tab.setAttribute("aria-pressed", String(tab === event.currentTarget));
      list();
    } }, name)));
  const rows = el("div", { class: "rows" });
  const detail = el("section", { class: "detail", "aria-label": "One piece of work" });
  const element = el("div", { class: "page memories sheet" },
    el("section", { class: "finder", "aria-label": "All work" }, el("h1", {}, "Memories"), el("label", { class: "search" }, icon("search"), search), layers, projects, rows), detail);

  async function look() {
    const question = search.value.trim();
    const mine = ++asking;
    await new Promise((done) => setTimeout(done, 250)); // wait until typing pauses
    if (mine !== asking) return;
    try {
      const answer = question ? /** @type {FoundWork[]} */ (await ask("search", { question })) : null;
      if (mine === asking) (found = answer), list();
    } catch (error) {
      say(error);
    }
  }

  function list() {
    if (!state) return;
    const fits = (/** @type {{ project: string, layer: string }} */ work) => (!project || work.project === project) && (!layer || work.layer === layer);
    const items = found
      ? found.filter(({ work }) => fits(work)).map(({ work, excerpts }) => row(work, excerpts[0]?.asked ?? ""))
      : state.work.threads.filter(fits).map((thread) => row(thread, ""));
    rows.replaceChildren(...items, ...(items.length ? [] : [el("p", { class: "hint" }, found ? "Nothing matches. Try other words." : "Nothing here.")]));
  }

  /** @param {{ id: string, name: string, project: string, layer: ThreadSummary["layer"], last_at: number, messages: number }} work @param {string} why */
  function row(work, why) {
    return el("a", { class: `row ${work.layer}`, href: `#/memories/${work.id}`, "aria-current": work.id === open ? "true" : undefined },
      el("i", { class: `dot ${work.layer}` }), el("span", { class: "name" }, work.name),
      why && why !== work.name && el("span", { class: "why" }, why),
      el("span", { class: "meta" }, `${work.layer === "archive" ? "" : `${NAMES[work.layer]}, `}${projectName(work.project)}, ${counted(work.messages, "message")}, ${day(work.last_at)}`));
  }

  async function read() {
    const wanted = open;
    if (!wanted) {
      shown = "";
      detail.replaceChildren(el("p", { class: "hint empty" }, "Pick a piece of work to read what was said and done."));
      return;
    }
    try {
      const work = /** @type {ThreadDetail} */ (await ask("thread", { id: wanted }));
      const now = JSON.stringify(work.exchanges) + work.thread.name + work.thread.pinned + work.thread.layer;
      const naming = detail.querySelector("form") && work.thread.id === reading;
      if (wanted !== open || now === shown || naming) return;
      reading = work.thread.id;
      shown = now;
      detail.replaceChildren(...conversation(work, async (what, given) => {
        try {
          await change(what, { id: work.thread.id, ...given });
          await refresh();
        } catch (error) {
          say(error);
        }
        shown = ""; // what is on screen may not be what was saved
        await read();
      }));
    } catch (error) {
      shown = "";
      detail.replaceChildren(el("p", { class: "hint empty" }, error instanceof Error ? error.message : "That failed."));
    }
  }

  return {
    element,
    update(next) {
      const changed = next.work !== state?.work;
      state = next;
      if (!changed) return;
      const names = [...new Set(next.work.threads.map((thread) => thread.project))].sort((a, b) => projectName(a).localeCompare(projectName(b)));
      projects.replaceChildren(el("option", { value: "" }, "All projects"), ...names.map((name) => el("option", { value: name, selected: name === project }, projectName(name))));
      list();
      void read();
    },
    go(id, wanted) {
      const inList = rows.querySelector(`a[href="#/memories/${CSS.escape(id ?? "")}"]`);
      if (wanted) project = wanted;
      open = id;
      element.classList.toggle("opened", id !== null);
      if (!state) return;
      list();
      void read();
      if (!inList) rows.querySelector("[aria-current]")?.scrollIntoView({ block: "center" });
      detail.scrollTop = 0;
    },
  };
}

/** @param {ThreadDetail} work @param {(what: string, given?: Record<string, string | boolean>) => Promise<void>} act @returns {HTMLElement[]} */
function conversation({ thread, exchanges }, act) {
  const title = el("h1", {}, thread.name);
  const last = exchanges.at(-1);
  const rename = () => editInPlace(title, "Name of this work", (name) => void act("rename", { name }));
  return [
    el("header", {},
      el("a", { class: "back", href: "#/memories" }, icon("back"), "All memories"),
      title,
      el("p", { class: "meta" }, el("i", { class: `dot ${thread.layer}` }), `${NAMES[thread.layer]}, ${projectName(thread.project)}, ${counted(thread.messages, "message")}, last ${ago(thread.last_at)}${thread.unfinished ? ", not committed" : ""}`),
      el("div", { class: "actions" },
        last && el("button", { type: "button", class: "main", click: () => void continueSession(last.session) }, icon("ring"), "Continue in a chat"),
        el("button", { type: "button", click: () => void act("pin", { pinned: !thread.pinned }) }, icon("pin"), thread.pinned ? "Unpin" : "Keep active"),
        el("button", { type: "button", click: () => void act("finish") }, icon("done"), "Mark as done"),
        el("button", { type: "button", click: rename }, icon("rename"), "Rename"))),
    el("ol", { class: "talk" }, ...exchanges.map((said) =>
      el("li", {},
        el("time", {}, clock(said.at)),
        el("div", { class: "you" }, long(said.asked)),
        ...said.decisions.map(({ question, picked, turned_down }) =>
          el("div", { class: "decision" }, el("p", {}, question), el("p", {}, el("strong", {}, `You picked: ${picked}`)), turned_down.length > 0 && el("p", { class: "meta" }, `Not: ${turned_down.join(", ")}`))),
        said.outcome && el("div", { class: "agent-said" }, ...markdown(said.outcome)),
        said.changed.length > 0 && el("details", {}, el("summary", {}, `${counted(said.changed.length, "file")} changed`), el("ul", {}, ...said.changed.map((file) => el("li", {}, file.replace(`${thread.project}/`, "")))))))),
  ];
}

/** Pasted output can be very long, so it starts folded. @param {string} text */
function long(text) {
  if (text.length < 900) return text;
  return el("details", { class: "long" }, el("summary", {}, `${text.slice(0, 300).trim()}…`), text);
}
