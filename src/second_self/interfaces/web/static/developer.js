/** What is known about you, why, and your say in it. */

import { counted, day, editInPlace, el, icon, say } from "./dom.js";
import { ask, change } from "./server.js";

/** @typedef {import("./types").KnownTrait} KnownTrait */

/** @returns {import("./types").View} */
export function developerView() {
  const lists = el("div", {});
  const element = el("div", { class: "page you" },
    el("header", {}, el("h1", {}, "About you"), el("p", { class: "lead" }, "Agents are told what is known. Each line rests on your own words, and you have the last say.")), lists);
  let shown = "";

  async function load() {
    try {
      const traits = /** @type {KnownTrait[]} */ (await ask("developer"));
      const now = JSON.stringify(traits);
      if (now === shown) return;
      shown = now;
      const unsure = traits.filter((trait) => trait.standing === "noticed");
      const known = traits.filter((trait) => trait.standing === "earned");
      lists.replaceChildren(
        ...(unsure.length ? group("Noticed, but not sure yet", "Agents are not told these at the start. Agree, or they count once you showed them in three sessions.", unsure) : []),
        ...(known.length ? group("Known", "Every connected agent is told these when it starts.", known) : []),
        ...(traits.length ? [] : [el("p", { class: "hint" }, "Nothing yet. Agents note what you show them about how you like to work.")]),
      );
    } catch (error) {
      say(error);
    }
  }

  /** @param {string} what @param {Record<string, string>} given */
  async function judge(what, given) {
    try {
      await change(what, given);
    } catch (error) {
      say(error);
    }
    shown = ""; // what is on screen may not be what was saved
    await load();
  }

  /** @param {string} title @param {string} hint @param {KnownTrait[]} traits */
  const group = (title, hint, traits) => [el("section", {}, el("div", { class: "group" }, el("h2", {}, title), el("p", { class: "hint" }, hint)), ...traits.map(claim))];

  /** What is said of you on one side, and your own words that prove it on the other. @param {KnownTrait} trait */
  function claim(trait) {
    const statement = el("h3", {}, trait.statement);
    const reword = () => editInPlace(statement, "What is true of you", (text) => void judge("correct", { id: trait.id, statement: text }));
    const why = trait.confirmed ? "You agreed" : `Shown in ${counted(trait.occasions, "session")}`;
    return el("article", { class: "trait" },
      el("div", { class: "claim" }, statement,
        el("div", { class: "actions" },
          !trait.confirmed && el("button", { type: "button", click: () => void judge("agree", { id: trait.id }) }, icon("done"), "That is true"),
          el("button", { type: "button", click: reword }, icon("rename"), "Reword"),
          el("button", { type: "button", class: "danger", click: () => confirm(`Forget this, and never learn it again?\n\n${trait.statement}`) && void judge("reject", { id: trait.id }) }, icon("close"), "Not true"),
          el("span", { class: "meta" }, why))),
      el("ul", { class: "quotes" }, ...trait.evidence.map(({ at, quote }) => el("li", {}, el("q", {}, quote), el("time", {}, day(at))))));
  }

  return { element, update: () => void load() };
}
