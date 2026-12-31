/** Who is in your group: whether they are there, what you may ask them about, and how to invite somebody. */

import { ago, counted, el, icon, say } from "./dom.js";
import { Kept } from "./kept.js";
import { often } from "./log.js";
import { act, isAtWork } from "./questions.js";
import { agentMark } from "./states.js";

/** @typedef {import("./types").Team} Team */
/** @typedef {import("./types").Person} Person */

/** @param {() => Promise<void>} refresh @param {(person: string) => void} only show what this one asked */
export function peopleStrip(refresh, only) {
  const element = el("section", { class: "people", "aria-label": "People" });
  const cells = new Kept(element);
  let chosen = "";
  /** @type {Team | null} */
  let team = null;

  function draw() {
    if (!team) return;
    const { people, invitation, busy } = team;
    cells.show([
      ...people.map((person) => {
        const asking = busy.some((line) => isAtWork(line) && line.person === person.name);
        const seen = person.online ? "" : person.seen_at ? `Last here ${ago(person.seen_at)}` : "Not seen yet";
        const shows = { ...person, seen_at: 0, asking, seen, chosen: chosen === person.name };
        return /** @type {import("./kept.js").Item} */ ([person.id, shows, () => cell(person, asking, seen)]);
      }),
      ["invite", invitation && [invitation, minutesLeft(invitation.until)], () => (invitation ? invited(invitation) : inviting())],
    ]);
  }

  /** @param {Person} person @param {boolean} asking @param {string} seen */
  function cell(person, asking, seen) {
    const { id, name } = person;
    const top = el("div", { class: "top" }, asking ? agentMark("working") : el("i", { class: person.online ? "there on" : "there" }), el("h2", {}, person.let_in ? el("a", { class: "visit", href: `#/team/${id}` }, name, icon("unfold")) : name), el("p", {}, asking ? el("strong", {}, "Asking now") : person.looking ? el("strong", {}, person.looking === "chat" ? "Reading a chat of yours" : "Looking at your map") : person.online ? "Online" : seen));
    if (!person.let_in) {
      return el("article", { class: "cell" }, top,
        el("p", { class: "meta" }, `${person.invited_by} invited them, from ${person.computer}. They can ask you nothing until you say yes.`),
        el("div", { class: "actions" }, el("button", { type: "button", class: "main", click: () => void act("team/let-in", { id }, refresh) }, "Let them in"), el("button", { type: "button", click: () => void act("team/remove", { id }, refresh) }, "Keep out")));
    }
    const open = person.projects.length ? `You can ask about ${person.projects.join(", ")}` : "No project of theirs is open to you";
    return el("article", { class: "cell" }, top,
      el("p", { class: "meta" }, `${often(person.asked)}, from ${person.computer}`),
      el("p", { class: "meta theirs", title: open }, person.rule === "off" ? "Their agent answers nobody right now" : open),
      el("div", { class: "links" },
        el("button", { type: "button", class: "plain", click: () => choose(chosen === name ? "" : name) }, chosen === name ? "Show everybody" : "Show what was asked"),
        el("button", { type: "button", class: "plain danger", click: () => {
          if (confirm(`Remove ${name}? Their agent can no longer ask yours, and yours cannot ask theirs. Others in the group decide for themselves.`)) void act("team/remove", { id }, refresh);
        } }, "Remove")));
  }

  /** @param {string} name */
  function choose(name) {
    chosen = name;
    only(name);
    draw();
  }

  const inviting = () =>
    el("article", { class: "cell" }, el("div", { class: "top" }, el("h2", {}, "Somebody new")), el("p", { class: "meta" }, "They need Second Self too, on the same network."),
      el("div", { class: "actions" }, el("button", { type: "button", click: () => void act("team/invite", {}, refresh) }, icon("team"), "Invite somebody")));

  /** @param {NonNullable<Team["invitation"]>} invitation */
  const invited = ({ code, until }) =>
    el("article", { class: "cell" }, el("div", { class: "top" }, el("h2", {}, "Your invitation"), el("p", {}, `${counted(minutesLeft(until), "minute")} left`)),
      el("code", { class: "code" }, code), el("p", { class: "meta" }, "For one person. They open Team on their computer, and join with this code."),
      el("div", { class: "actions" }, el("button", { type: "button", class: "main", click: () => void copy(code) }, "Copy"), el("button", { type: "button", click: () => void act("team/uninvite", {}, refresh) }, "Take it back")));

  return {
    element,
    /** @param {Team} now */
    update(now) {
      team = now;
      if (chosen && !now.people.some(({ name }) => name === chosen)) choose("");
      draw();
    },
  };
}

/** @param {number} until */
const minutesLeft = (until) => Math.max(1, Math.ceil((until - Date.now() / 1000) / 60));

/** @param {string} code */
async function copy(code) {
  try {
    await navigator.clipboard.writeText(code);
    say("Copied. Send it to one person.");
  } catch {
    say("Copying did not work here. Select the code and copy it yourself.");
  }
}
