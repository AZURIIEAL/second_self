/** The sheet with the map: you walk from work to work on it, and beside it stands what is known about it. */

import { el, icon, projectName } from "./dom.js";
import { fileAddress } from "./ties.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./map.js").Standing} Standing */

/**
 * @param {import("./map.js").MemoryMap} map
 * @param {ReturnType<typeof import("./about.js").about>} around stands beside it while you are in front of something
 * @param {{ element: HTMLElement, update(state: State): void }} quiet stands there while you are not
 * @param {{ title: string, hint: string, none: string }} words
 */
export function walkSheet(map, around, quiet, words) {
  const ALL = map.whose.map;
  const hint = el("p", { class: "hint", role: "status" });
  const back = el("a", { class: "button", hidden: true }, icon("back"), "Back");
  const all = el("a", { class: "button", href: ALL, hidden: true }, "All work");
  const search = el("input", { type: "search", placeholder: "Find work or a file", "aria-label": "Find work or a file", input: look });
  const list = el("div", { class: "list" }, quiet.element, around.element);
  /** @type {State | null} */
  let state = null;
  /** @type {Standing} */
  let standing = { id: null, file: "" };
  /** Where you walked, so that you can go back the same way. @type {string[]} */
  const walked = [];

  function look() {
    if (standing.id !== null || standing.file) location.hash = ALL; // that shows what was found as well
    else show();
  }

  /** The map and what stands beside it, for where you are now. */
  function show() {
    if (!state) return;
    const wanted = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const has = (/** @type {string} */ text) => wanted.every((word) => text.toLowerCase().includes(word));
    const thread = map.threads.get(standing.id ?? "");
    const file = state.tied.files.find(({ path }) => path === standing.file);
    const looking = !thread && !file && wanted.length > 0;
    const found = looking ? state.work.threads.filter(({ name, project }) => has(`${name} ${projectName(project)}`)).sort((a, b) => a.quiet_for - b.quiet_for) : [];
    if (thread) void around.showWork(thread);
    else if (file) around.showFile(file);
    else if (looking) around.showFound(found, state.tied.files.filter(({ path }) => has(path)));
    map.find(looking ? new Set(found.map(({ id }) => id)) : null);
    quiet.element.hidden = Boolean(thread || file || looking);
    around.element.hidden = !quiet.element.hidden;
    all.hidden = !thread && !file;
    const before = walked.at(-2);
    back.hidden = all.hidden || before === undefined;
    if (before) back.href = before;
    const left = map.left ? ` The list has ${map.left} more.` : "";
    hint.textContent = thread ? (map.ties.of(thread.id).length ? `Around it is the work that used the same files.${left} Click to walk on.` : "It shares no files with other work.")
      : file ? `All work that read or changed this file. The latest is at the top, and the rest follows clockwise.${left}`
      : state.work.threads.length ? words.hint : words.none;
  }

  /** @param {KeyboardEvent} event */
  function keys(event) {
    if (event.defaultPrevented || !map.stage.isConnected) return;
    const typing = event.target instanceof Element && event.target.closest("input, textarea, select, [contenteditable]") !== null;
    if (!typing && !event.ctrlKey && !event.metaKey && !event.altKey && map.canZoom && map.lens.press(event)) return;
    if (event.key !== "Escape") return;
    if (standing.id !== null || standing.file) location.hash = ALL;
    else if (search.value) (search.value = ""), show();
    else if (map.isClose) map.whole();
  }
  addEventListener("keydown", keys);

  return {
    element: el("section", { class: "sheet memory", "aria-label": words.title },
      el("div", { class: "map" },
        el("header", {}, el("div", {}, el("h2", {}, words.title), hint), back, all, el("label", { class: "search" }, icon("search"), search)),
        map.stage, map.legend),
      el("div", { class: "beside" }, list)),
    /** @param {State} next */
    update(next) {
      state = next;
      map.update(next);
      quiet.update(next);
      show();
    },
    /** @param {string | null} id @param {string} file */
    go(id, file) {
      standing = { id, file };
      const address = id !== null ? `${ALL}/${id}` : file ? fileAddress(file, map.whose) : "";
      if (!address) walked.length = 0;
      else if (walked.at(-2) === address) walked.pop();
      else if (walked.at(-1) !== address) walked.push(address);
      map.stand(standing);
      list.scrollTop = 0;
      show();
    },
    leave: () => removeEventListener("keydown", keys),
  };
}
