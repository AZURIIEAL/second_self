/** The lists beside the map. Whatever you point at in them lights up on the map. */

import { ago, counted, el, icon, projectName } from "./dom.js";
import { fileAddress, fileName } from "./ties.js";

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").SharedFile} SharedFile */
/** @typedef {import("./map.js").MemoryMap} MemoryMap */

/** @param {ThreadSummary} thread @param {MemoryMap} map @param {string} [why] it is in this list */
export function workRow(thread, map, why) {
  const [on, off] = [() => map.show(thread.id), () => map.show(null)];
  return el("a", { class: `row ${thread.layer}`, href: `${map.whose.map}/${thread.id}`, pointerenter: on, pointerleave: off, focus: on, blur: off },
    el("i", { class: `dot ${thread.layer}` }),
    el("span", { class: "name" }, thread.name),
    el("span", { class: "meta" }, why ?? `${projectName(thread.project)}, ${ago(thread.last_at)}${thread.unfinished ? ", not committed" : ""}`));
}

/** @param {SharedFile} file @param {import("./whose.js").Whose} whose */
export function fileRow({ path, threads }, whose) {
  return el("a", { class: "row", href: fileAddress(path, whose), title: path },
    icon("changes"),
    el("span", { class: "name" }, fileName(path)),
    el("span", { class: "meta" }, usedIn(threads.length)));
}

/** @param {number} count */
export const usedIn = (count) => `Used in ${counted(count, "piece")} of work`;

/** A list with its name, or nothing if it is empty. @param {string} title @param {HTMLElement[]} rows */
export function part(title, rows) {
  return rows.length > 0 && el("section", {}, el("h2", {}, title), el("div", { class: "rows" }, ...rows));
}
