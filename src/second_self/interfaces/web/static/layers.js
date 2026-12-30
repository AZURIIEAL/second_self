/** How close a piece of work is, in words. */

import { ago, counted, el, projectName } from "./dom.js";

export const LAYERS = { active: "Active", recent: "Recent", archive: "Archive" };

/** @param {import("./types").ThreadSummary} thread */
export function inShort(thread) {
  return el("p", { class: "meta" }, el("i", { class: `dot ${thread.layer}` }),
    `${LAYERS[thread.layer]}, ${projectName(thread.project)}, ${counted(thread.messages, "message")}, last ${ago(thread.last_at)}${thread.unfinished ? ", not committed" : ""}`);
}
