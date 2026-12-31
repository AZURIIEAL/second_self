/** What stands beside the map while you are in front of nothing: what needs you, and what is near. */

import { ago, el, projectName, renew } from "./dom.js";
import { openCard } from "./open.js";
import { fileRow, part, workRow } from "./rows.js";
import { mostUsed } from "./ties.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./map.js").MemoryMap} MemoryMap */

const OWN = 4;
const FILES = 5;

/** @param {MemoryMap} map @param {() => Promise<void>} readOpen */
export function rest(map, readOpen) {
  const open = openCard(readOpen);
  const near = el("div", { class: "near" });
  return {
    element: el("div", { class: "rest" }, open.element, near),
    /** @param {State} state */
    update(state) {
      open.update(state);
      const warm = state.work.threads.filter((thread) => thread.layer !== "archive").sort((a, b) => a.quiet_for - b.quiet_for);
      const own = state.open.own_commits.slice(0, OWN);
      renew(near,
        part("Still warm", warm.map((thread) => workRow(thread, map))),
        own.length > 0 && el("section", {}, el("h2", {}, "Committed by you"), el("p", { class: "hint" }, "While no agent was at work there."),
          el("ul", { class: "own" }, ...own.map(({ subject, project, at }) => el("li", {}, el("p", {}, subject), el("p", { class: "meta" }, `${projectName(project)}, ${ago(at)}`))))),
        part("Files you come back to", [...state.tied.files].sort(mostUsed).slice(0, FILES).map((file) => fileRow(file, map.whose))));
    },
  };
}
