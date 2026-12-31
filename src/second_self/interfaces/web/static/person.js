/** The work of somebody in your group: their map, where their agents are, and their chats. You can look, and change nothing. */

import { about } from "./about.js";
import { ago, counted, el, icon, renew } from "./dom.js";
import { MemoryMap } from "./map.js";
import { memoriesView } from "./memories.js";
import { agentCard } from "./now.js";
import { fileRow, part, workRow } from "./rows.js";
import { Looking } from "./sight.js";
import { mostUsed } from "./ties.js";
import { walkSheet } from "./walk.js";
import { theirs } from "./whose.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").Team} Team */
/** @typedef {import("./whose.js").Friend} Friend */

const LOOK_EVERY = 3000; // milliseconds
const NEAR = 9;
const FILES = 5;
const nothing = async () => {}; // there is nothing of your own to read again

/** @param {string} id of this person, or "me" for what the others see of you @returns {import("./types").View} */
export function personView(id) {
  const own = id === "me";
  const looking = new Looking(id);
  const element = el("div", { class: "page now person" }, el("p", { class: "hint" }, own ? "One moment." : "Asking their computer."));
  /** @type {Team | null} */
  let team = null;
  /** Why there is nothing to see. @type {string | null} */
  let problem = null;
  let asked = false;
  let at = { chats: false, id: /** @type {string | null} */ (null), project: "", file: "" };
  /** @type {ReturnType<typeof build> | null} */
  let parts = null;
  let left = false;

  async function look() {
    let changed = !asked;
    try {
      changed = (await looking.look(at.chats && at.id !== null)) || changed || problem !== null;
      problem = null;
    } catch (error) {
      const now = error instanceof TypeError ? null : error instanceof Error ? error.message : "That failed."; // that the program is gone is said elsewhere
      if (now === null) return;
      changed ||= now !== problem;
      problem = now;
    }
    asked = true;
    if (changed) show();
  }

  async function follow() {
    while (!left) {
      if (!document.hidden) await look(); // never twice at once: somebody who is not there takes a while
      await new Promise((done) => setTimeout(done, LOOK_EVERY));
    }
  }
  void follow();

  /** @param {string} name */
  function build(name) {
    const whose = theirs(id, name);
    /** @type {Friend} */
    const friend = {
      whose, name, chats: () => looking.chats, thread: (work) => looking.thread(work), search: (words) => looking.search(words),
      closed: own ? "You do not share chats, so they only see the name." : `${name} does not share chats, so you only see the name. Your agent can still ask theirs about it.`,
    };
    const map = new MemoryMap(nothing, whose);
    const near = el("div", { class: "near" });
    const quiet = { element: near, update: (/** @type {State} */ { work, tied }) => renew(near,
      part("Worked on last", [...work.threads].sort((a, b) => a.quiet_for - b.quiet_for).slice(0, NEAR).map((thread) => workRow(thread, map))),
      part(own ? "Files you come back to" : `Files ${name} comes back to`, [...tied.files].sort(mostUsed).slice(0, FILES).map((file) => fileRow(file, whose)))) };
    const sheet = walkSheet(map, about(map, nothing, friend), quiet, own
      ? { title: "Your work, as your group sees it", hint: "Locked projects are not here. Nobody is told that they exist.", none: "Every project of yours is locked, so there is nothing to see." }
      : { title: `${name}'s work`, hint: `The middle is what ${name} did last. Each project they left open has its own direction. Click a project or a piece of work to go closer.`, none: `There is no work of ${name} to see.` });
    const tabs = [["Map", whose.map], ["Chats", whose.chats]].map(([word = "", href]) => el("a", { href }, word));
    const choice = el("nav", { class: "tabs", "aria-label": own ? "What they see" : `Work of ${name}` }, ...tabs);
    const summary = el("p", {});
    const agents = el("section", { class: "agents", "aria-label": own ? "Your agents" : `Agents of ${name}` });
    const chats = el("div", { class: "chats-of" });
    const closed = el("section", { class: "sheet closed", role: "status" });
    element.replaceChildren(
      el("a", { class: "up", href: "#/team" }, icon("back"), "Team"),
      el("header", {}, el("h1", {}, own ? "What they see" : name), summary, choice),
      agents, sheet.element, chats, closed);
    return { name, friend, whose, summary, choice, tabs, agents, sheet, chats, closed, talks: /** @type {import("./types").View | null} */ (null), where: "" };
  }

  function show() {
    if (!team || !asked) return;
    const person = team.people.find((one) => one.id === id);
    const name = own ? team.group?.me ?? "you" : person?.name ?? "Somebody";
    if (!parts || parts.name !== name) parts?.sheet.leave(), (parts = build(name));
    const { friend, whose, summary, choice, tabs, agents, sheet, chats, closed } = parts;
    const { state } = looking;
    const here = problem === null;
    const reading = here && at.chats && looking.chats;
    const busy = state.agents.filter(({ working }) => working).length;
    const away = !own && person?.online === false;
    summary.textContent = !here ? (away && person?.seen_at ? `Last here ${ago(person.seen_at)}` : "") : busy ? `${counted(busy, "agent")} working` : own ? "" : "No agent is working";
    agents.hidden = !here || at.chats || state.agents.length === 0;
    renew(agents, ...state.agents.map((agent) => agentCard({ ...agent, asked: agent.asked || agent.thread_name }, {
      address: looking.chats ? whose.chats : whose.map, open: looking.chats ? "Read this chat" : "Show on the map", ...(!agent.working && !own && { turn: "Their turn" }),
    })));
    tabs[0]?.toggleAttribute("aria-current", !at.chats);
    tabs[1]?.toggleAttribute("aria-current", at.chats);
    choice.hidden = !here;
    sheet.element.hidden = !here || at.chats;
    chats.hidden = !reading;
    closed.hidden = here && (!at.chats || looking.chats);
    if (!looking.chats || !here) (parts.talks = null), chats.replaceChildren(); // what may not be read any more does not stay
    if (!closed.hidden) renew(closed, here ? unshared(name, whose.map) : unseen(name, away, problem ?? ""));
    const where = JSON.stringify([at, reading, here]);
    const moved = parts.where !== where; // what is being read stays where it is while the rest is kept up to date
    parts.where = where;
    if (reading) {
      const talks = (parts.talks ??= memoriesView(nothing, friend));
      if (!talks.element.isConnected) chats.replaceChildren(talks.element);
      talks.update(state);
      if (moved) talks.go?.(at.id, at.project, "");
    } else if (here && !at.chats) {
      sheet.update(state);
      if (moved) sheet.go(at.id, at.file);
    }
  }

  /** @param {string} name @param {string} map */
  const unshared = (name, map) =>
    el("div", {}, icon("lock"), el("h2", {}, own ? "You do not share your chats" : `${name} does not share chats`),
      el("p", { class: "hint" }, own ? "Your group sees the map and the names of your work. Switch it on under Team, and they can read every chat here." : "You see the map and the names of the work, but not what was said. Your agent can still ask theirs."),
      el("a", { class: "button", href: own ? "#/team" : map }, own ? "Go to Team" : "Back to the map"));

  /** @param {string} name @param {boolean} away @param {string} why */
  const unseen = (name, away, why) =>
    el("div", {}, away ? el("i", { class: "there" }) : icon("lock"), el("h2", {}, away ? `${name} is not here right now` : own ? "They see nothing right now" : "There is nothing to see right now"),
      el("p", { class: "hint" }, away ? "Their work is only on their own computer, and nothing of it is kept on yours. It shows up here as soon as they are back." : why));

  return {
    element,
    update(state) {
      const same = JSON.stringify([state.team.people, state.team.group]) === JSON.stringify([team?.people, team?.group]);
      team = state.team;
      if (!same || !parts) show();
    },
    go(rest, project, file) {
      const [first = "", second = ""] = (rest ?? "").split("/");
      const chats = first === "chats";
      at = { chats, id: (chats ? second : first) || null, project, file };
      show();
    },
    leave() {
      left = true;
      parts?.sheet.leave();
    },
  };
}
