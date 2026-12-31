/** The people you work with: who they are, what they may ask about, and everything that was asked. */

import { el } from "./dom.js";
import { joiningView } from "./joining.js";
import { Kept } from "./kept.js";
import { lockButton } from "./locks.js";
import { TeamLog } from "./log.js";
import { peopleStrip } from "./people.js";
import { act } from "./questions.js";
import { chatsSwitch } from "./sharing.js";

/** @typedef {import("./types").Team} Team */

const LOOK_EVERY = 3000; // milliseconds
const RULES = /** @type {const} */ ([["itself", "Answers by itself"], ["ask", "Asks me first"], ["off", "Answers nobody"]]);
const SAID = {
  itself: "Your agent answers questions about your open projects, without you.",
  ask: "Your agent prepares an answer, and nothing goes out before you send it.",
  off: "Nobody is answered, and nobody can look at your work.",
};

/** @param {() => Promise<void>} refresh @returns {import("./types").View} */
export function teamView(refresh) {
  const element = el("div", { class: "page team" });
  const locks = el("div", { class: "locks" });
  const lockRows = new Kept(locks);
  const about = el("p", { class: "hint" });
  const sharing = chatsSwitch(refresh);
  const projects = el("section", {}, el("h2", {}, "What they can see"), about, sharing.element, locks);
  const joining = joiningView(refresh, projects);
  const group = groupView(refresh, projects);
  /** @type {boolean | null} */
  let inGroup = null;
  const looking = setInterval(() => inGroup && !document.hidden && void group.log.read().catch(() => {}), LOOK_EVERY); // that the program is gone is said elsewhere
  return {
    element,
    update(state) {
      const { team } = state;
      sharing.update(state);
      sharing.element.hidden = !team.group;
      lockRows.show(team.projects.map((project) => [project.path, project, () => lockButton(project, refresh)]));
      about.textContent = team.projects.length === 0 ? "Nothing is remembered yet." : team.group ? "Your group sees the map of your open projects, and which agent works where. Their agents can ask about them. A project is open until you lock it, here or on your map." : "Every project is open until you lock it. Lock what is private now, before anybody can ask.";
      const now = team.group !== null;
      if (now !== inGroup) {
        inGroup = now;
        if (now) group.take(projects);
        else joining.element.append(projects);
        element.replaceChildren(...(now ? group.elements : [joining.element]));
      }
      if (now) group.update(team);
      else joining.update(team.suggested_name);
    },
    leave: () => clearInterval(looking),
  };
}

/** @param {() => Promise<void>} refresh @param {HTMLElement} projects */
function groupView(refresh, projects) {
  const log = new TeamLog(refresh);
  const people = peopleStrip(refresh, (person) => log.only(person));
  const [title, lead, trouble] = [el("h1", {}), el("p", { class: "lead" }), el("p", { class: "trouble", role: "status", hidden: true })];
  const rule = el("select", { "aria-label": "How your agent answers", change: () => void act("team/rule", { rule: rule.value }, refresh) }, ...RULES.map(([value, name]) => el("option", { value }, name)));
  const limits = limitsPart(refresh);
  const side = el("div", {}, projects, limits.element);
  return {
    log,
    elements: [el("header", {}, title, lead, rule), trouble, people.element, el("div", { class: "areas" }, log.element, side)],
    /** @param {HTMLElement} part */
    take: (part) => side.prepend(part),
    /** @param {Team} team */
    update(team) {
      if (!team.group) return;
      title.textContent = team.group.name;
      lead.textContent = SAID[team.group.rule];
      if (document.activeElement !== rule) rule.value = team.group.rule;
      trouble.hidden = !team.problem;
      trouble.textContent = team.problem;
      people.update(team);
      limits.update(team.group);
      log.update(team.waiting);
    },
  };
}

/** How much of your plan the others may use, and the way out. @param {() => Promise<void>} refresh */
function limitsPart(refresh) {
  const number = (/** @type {number} */ min, /** @type {number} */ max) => el("input", { type: "number", min, max, required: true, inputmode: "numeric" });
  const [a_day, longest, me] = [number(1, 500), number(30, 600), el("p", { class: "hint" })];
  const form = el("form", { class: "limits" },
    el("label", {}, el("span", {}, "Questions a day, from each person"), a_day),
    el("label", {}, el("span", {}, "Seconds for one answer"), longest),
    el("div", { class: "actions" }, el("button", { type: "submit" }, "Save")));
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    void act("team/limits", { a_day: a_day.value, longest: longest.value }, refresh);
  });
  const leave = () => confirm("Leave this group? Nobody in it can ask your agent any more, and yours cannot ask theirs. The log stays.") && void act("team/leave", {}, refresh);
  let was = "";
  return {
    element: el("section", {}, el("h2", {}, "Limits"), el("p", { class: "hint" }, "Answers are written by Claude, with your plan."), form, me, el("button", { type: "button", class: "plain danger", click: leave }, "Leave the group")),
    /** @param {NonNullable<Team["group"]>} group */
    update(group) {
      me.textContent = `The others know you as ${group.me}.`;
      const now = `${group.a_day} ${group.longest}`;
      if (now === was) return; // what is being typed stays
      was = now;
      [a_day.value, longest.value] = [String(group.a_day), String(group.longest)];
    },
  };
}
