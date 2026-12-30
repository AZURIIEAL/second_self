/** What is happening at this moment: the agents, and the work that is still warm. */

import { ago, counted, duration, el, icon, projectName } from "./dom.js";
import { MemoryMap } from "./map.js";
import { openCard } from "./open.js";
import { act, isAtWork } from "./questions.js";
import { NAMES, agentMark } from "./states.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").AgentAtWork} AgentAtWork */
/** @typedef {import("./types").ThreadSummary} ThreadSummary */

const OWN = 4;

/** @param {() => Promise<void>} readOpen @param {() => Promise<void>} readTeam @returns {import("./types").View} */
export function nowView(readOpen, readTeam) {
  const map = new MemoryMap(readTeam);
  const agents = el("section", { class: "agents", "aria-label": "Agents" });
  const open = openCard(readOpen);
  const warm = el("div", { class: "rows" });
  const own = el("ul", { class: "own" });
  const ownPart = el("section", {}, el("h2", {}, "Committed by you"), el("p", { class: "hint" }, "While no agent was at work there."), own);
  const summary = el("p", {});
  /** @type {State["work"] | null} */
  let drawn = null;
  const element = el(
    "div",
    { class: "page now" },
    el("header", {}, el("h1", {}, "Now"), summary),
    agents,
    el("div", { class: "areas" },
      el("div", {}, open.element, ownPart),
      el("div", {}, el("section", { class: "sheet memory" }, el("h2", {}, "Your memory"), el("p", { class: "hint" }, "The middle is what you are on now. Work drifts outwards while you do other things."), map.element),
        el("section", { class: "warm" }, el("h2", {}, "Still warm"), warm))),
  );
  return {
    element,
    update(state) {
      const visits = state.team.busy.filter(isAtWork);
      const working = state.agents.filter((agent) => agent.working).length + visits.length;
      summary.replaceChildren(working ? `${counted(working, "agent")} working` : "No agent is working");
      agents.replaceChildren(...visits.map((line) => visitCard(line, readTeam)), ...state.agents.map(agentCard), ...(working || state.agents.length ? [] : [nobody()]));
      map.update(state);
      open.update(state);
      const commits = state.open.own_commits;
      ownPart.hidden = commits.length === 0;
      own.replaceChildren(...commits.slice(0, OWN).map(({ subject, project, at }) => el("li", {}, el("p", {}, subject), el("p", { class: "meta" }, `${projectName(project)}, ${ago(at)}`))));
      if (drawn === state.work) return;
      drawn = state.work;
      const threads = state.work.threads.filter((thread) => thread.layer !== "archive").sort((a, b) => a.quiet_for - b.quiet_for);
      warm.replaceChildren(...threads.map((thread) => row(thread, map)), ...(threads.length ? [] : [el("p", { class: "hint" }, "Nothing yet. Work shows up here as soon as you talk to an agent.")]));
    },
  };
}

/** @param {AgentAtWork} agent */
function agentCard(agent) {
  const state = agent.working ? "working" : "idle";
  return el(
    "article",
    { class: "cell" },
    el("div", { class: "top" }, agentMark(state), el("h2", {}, projectName(agent.project)), el("p", {}, el("strong", {}, NAMES[state]), " ", el("time", {}, `for ${duration(agent.since)}`))),
    agent.asked && el("p", { class: "asked" }, agent.asked),
    agent.doing && el("p", { class: "doing" }, icon("arrow"), el("span", {}, agent.doing)),
    ...agent.helpers.map((helper) => el("p", { class: "doing helper" }, icon("arrow"), el("span", {}, helper))),
    agent.thread && el("a", { class: "go", href: `#/memories/${agent.thread}` }, "Open this work"),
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

/** @param {ThreadSummary} thread @param {MemoryMap} map */
function row(thread, map) {
  return el(
    "a",
    { class: `row ${thread.layer}`, href: `#/memories/${thread.id}`, pointerenter: () => map.show(thread.id), pointerleave: () => map.show(null), focus: () => map.show(thread.id), blur: () => map.show(null) },
    el("i", { class: `dot ${thread.layer}` }),
    el("span", { class: "name" }, thread.name),
    el("span", { class: "meta" }, `${projectName(thread.project)}, ${ago(thread.last_at)}${thread.unfinished ? ", not committed" : ""}`),
  );
}
