/** What is happening at this moment: the agents, and the map of your memory. */

import { counted, duration, el, icon, projectName } from "./dom.js";
import { about } from "./about.js";
import { MemoryMap } from "./map.js";
import { act, isAtWork } from "./questions.js";
import { rest } from "./rest.js";
import { NAMES, agentMark } from "./states.js";
import { walkSheet } from "./walk.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").AgentAtWork} AgentAtWork */

/** @param {() => Promise<void>} readOpen @param {() => Promise<void>} readWork @param {() => Promise<void>} readTeam @returns {import("./types").View} */
export function nowView(readOpen, readWork, readTeam) {
  const map = new MemoryMap(readTeam);
  const around = about(map, readWork);
  const quiet = rest(map, readOpen);
  const agents = el("section", { class: "agents", "aria-label": "Agents" });
  const summary = el("p", {});
  const sheet = walkSheet(map, around, quiet, {
    title: "Your memory", hint: "The middle is now, and the circles count the messages since. Each project has its own direction. Click a project or a piece of work to go closer.",
    none: "Nothing yet. Work shows up here as soon as you talk to an agent.",
  });

  return {
    element: el("div", { class: "page now" },
      el("header", {}, el("h1", {}, "Now"), summary),
      agents,
      sheet.element),
    update(next) {
      const visits = next.team.busy.filter(isAtWork);
      const working = next.agents.filter((agent) => agent.working).length + visits.length;
      summary.replaceChildren(working ? `${counted(working, "agent")} working` : "No agent is working");
      agents.replaceChildren(...visits.map((line) => visitCard(line, readTeam)), ...next.agents.map((agent) => agentCard(agent)), ...(visits.length || next.agents.length ? [] : [nobody()]));
      sheet.update(next);
    },
    go: (id, _project, file) => sheet.go(id, file),
    leave: () => sheet.leave(),
  };
}

/** @param {AgentAtWork} agent @param {{ address?: string, open?: string, turn?: string }} [how] where its work is, what the link there says, and how it stands */
export function agentCard(agent, { address = "#/memories", open = "Open this work", turn } = {}) {
  const state = agent.working ? "working" : "idle";
  return el(
    "article",
    { class: "cell" },
    el("div", { class: "top" }, agentMark(state), el("h2", {}, projectName(agent.project)), el("p", {}, el("strong", {}, turn ?? NAMES[state]), " ", el("time", {}, `for ${duration(agent.since)}`))),
    agent.asked && el("p", { class: "asked" }, agent.asked),
    agent.doing && el("p", { class: "doing" }, icon("arrow"), el("span", {}, agent.doing)),
    ...agent.helpers.map((helper) => el("p", { class: "doing helper" }, icon("arrow"), el("span", {}, helper))),
    agent.thread && el("a", { class: "go", href: `${address}/${agent.thread}` }, open),
  );
}

/** Your agent, while it answers the agent of somebody else. @param {import("./types").LogLine} line @param {() => Promise<void>} refresh */
function visitCard(line, refresh) {
  return el("article", { class: "cell" },
    el("div", { class: "top" }, agentMark("working"), el("h2", {}, `Answering ${line.person}`), el("p", {}, el("strong", {}, NAMES.working), ` on ${projectName(line.project)}`)),
    el("p", { class: "asked" }, line.question),
    line.doing && el("p", { class: "doing" }, icon("arrow"), el("span", {}, line.doing)),
    el("div", { class: "links" }, el("a", { class: "go", href: "#/team" }, "See it"), el("button", { type: "button", class: "plain", click: () => void act("team/stop", { id: line.id }, refresh) }, "Stop")));
}

function nobody() {
  return el("article", { class: "cell" }, el("p", { class: "hint" }, "No agent is running. Start Claude Code in any project and it shows up here."));
}
