/** What was left open: questions nobody answered, changes nobody committed, tests that fail. */

import { ago, counted, el, icon, projectName, say } from "./dom.js";
import { change } from "./server.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").OpenEnd} OpenEnd */

const SHOWN = 5; // the others are one click away
const FILES = 4;

/** @param {() => Promise<void>} refresh reads again what is open */
export function openCard(refresh) {
  const rows = el("ul", { class: "ends" });
  const more = el("button", { class: "more", type: "button", click: () => { all = !all; draw(); } });
  const element = el("section", { class: "open" }, el("h2", {}, "Left open"), rows, more);
  let all = false;
  /** @type {OpenEnd[]} */
  let ends = [];
  /** Settled just now, and still here for whoever clicked by mistake. @type {Map<string, OpenEnd>} */
  const settled = new Map();

  /** @param {OpenEnd} end @param {boolean} done */
  async function settle(end, done) {
    if (!end.message) return;
    try {
      await change("settle", { id: end.message, settled: done });
      if (done) settled.set(end.message, end);
      else settled.delete(end.message);
      await refresh();
      draw();
    } catch (error) {
      say(error);
    }
  }

  function draw() {
    const listed = [...ends, ...settled.values()].sort((a, b) => b.at - a.at);
    const shown = all ? listed : listed.slice(0, SHOWN);
    rows.replaceChildren(...shown.map((end) => (settled.has(end.message ?? "") ? undo(end) : row(end))));
    if (listed.length === 0) rows.append(el("li", { class: "hint" }, "Nothing. Every question got an answer, and everything is committed."));
    more.hidden = listed.length <= SHOWN;
    more.textContent = all ? "Show fewer" : `Show all ${listed.length}`;
  }

  /** @param {OpenEnd} end */
  const row = (end) =>
    el("li", {},
      icon(end.kind),
      el("div", { class: "what" }, ...inWords(end), el("p", { class: "meta" }, `${projectName(end.project)}, ${ago(end.at)}`)),
      el("div", { class: "actions" },
        end.thread && el("a", { href: `#/memories/${end.thread}` }, "Read"),
        end.kind === "question" && el("button", { type: "button", click: () => void settle(end, true) }, "Settled")));

  /** @param {OpenEnd} end */
  const undo = (end) =>
    el("li", { class: "settled" },
      el("p", { class: "what meta" }, `Settled: ${end.questions.join(" ")}`),
      el("div", { class: "actions" }, el("button", { type: "button", click: () => void settle(end, false) }, "Undo")));

  return {
    element,
    /** @param {State} state */
    update(state) {
      const busy = new Set(state.agents.filter((agent) => agent.working).map((agent) => agent.project));
      // Changes an agent is making at this moment are not left behind.
      ends = state.open.ends.filter((end) => end.kind !== "changes" || !busy.has(end.project));
      for (const end of ends) if (end.message) settled.delete(end.message);
      draw();
    },
  };
}

/** @param {OpenEnd} end */
function inWords(end) {
  if (end.kind === "question") return [...end.questions.map((question) => el("p", {}, question)), end.about && el("p", { class: "about" }, end.about)];
  if (end.kind === "tests") return [el("p", {}, "The tests failed the last time they ran.")];
  return [
    el("p", {}, `${counted(end.files.length, "file")} changed and not committed: ${named(end.files)}`),
    ...(end.by_hand.length ? [el("p", { class: "meta" }, `Changed by you: ${named(end.by_hand)}`)] : []),
  ];
}

/** @param {string[]} files */
function named(files) {
  return files.slice(0, FILES).join(", ") + (files.length > FILES ? ` and ${files.length - FILES} more` : "");
}
