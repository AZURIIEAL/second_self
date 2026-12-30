/** What is happening at this moment: the agents, and the map of your memory. */

import { counted, duration, el, icon, projectName } from "./dom.js";
import { about } from "./about.js";
import { MemoryMap } from "./map.js";
import { act, isAtWork } from "./questions.js";
import { rest } from "./rest.js";
import { NAMES, agentMark } from "./states.js";
import { fileAddress } from "./ties.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").AgentAtWork} AgentAtWork */
/** @typedef {import("./map.js").Standing} Standing */

const ALL = "#/now";

/** @param {() => Promise<void>} readOpen @param {() => Promise<void>} readWork @param {() => Promise<void>} readTeam @returns {import("./types").View} */
export function nowView(readOpen, readWork, readTeam) {
  const map = new MemoryMap(readTeam);
  const around = about(map, readWork);
  const quiet = rest(map, readOpen);
  const agents = el("section", { class: "agents", "aria-label": "Agents" });
  const summary = el("p", {});
  const hint = el("p", { class: "hint", role: "status" });
  const back = el("a", { class: "button", hidden: true }, icon("back"), "Back");
  const all = el("a", { class: "button", href: ALL, hidden: true }, "All work");
  const search = el("input", { type: "search", placeholder: "Find work or a file", "aria-label": "Find work or a file", input: look });
  const list = el("div", { class: "list" }, quiet.element, around.element);
  /** @type {State | null} */
  let state = null;
  /** @type {Standing} */
  let standing = { id: null, file: "" };
  /** Where you walked, so that you can go back the same way. @type {string[]} */
  const walked = [];

  function look() {
    if (standing.id !== null || standing.file) location.hash = ALL; // that shows what was found as well
    else show();
  }

  /** The map and what stands beside it, for where you are now. */
  function show() {
    if (!state) return;
    const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const has = (/** @type {string} */ text) => words.every((word) => text.toLowerCase().includes(word));
    const thread = map.threads.get(standing.id ?? "");
    const file = state.tied.files.find(({ path }) => path === standing.file);
    const looking = !thread && !file && words.length > 0;
    const found = looking ? state.work.threads.filter(({ name, project }) => has(`${name} ${projectName(project)}`)).sort((a, b) => a.quiet_for - b.quiet_for) : [];
    if (thread) void around.showWork(thread);
    else if (file) around.showFile(file);
    else if (looking) around.showFound(found, state.tied.files.filter(({ path }) => has(path)));
    map.find(looking ? new Set(found.map(({ id }) => id)) : null);
    quiet.element.hidden = Boolean(thread || file || looking);
    around.element.hidden = !quiet.element.hidden;
    all.hidden = !thread && !file;
    const before = walked.at(-2);
    back.hidden = all.hidden || before === undefined;
    if (before) back.href = before;
    const left = map.left ? ` The list has ${map.left} more.` : "";
    hint.textContent = thread ? (map.ties.of(thread.id).length ? `Around it is the work that used the same files.${left} Click to walk on.` : "It shares no files with other work.")
      : file ? `All work that read or changed this file. The latest is at the top, and the rest follows clockwise.${left}`
      : state.work.threads.length ? "Each island is a project. A line means that the same files were used. Click work to stand in front of it."
      : "Nothing yet. Work shows up here as soon as you talk to an agent.";
  }

  /** @param {KeyboardEvent} event */
  function escape(event) {
    if (event.key !== "Escape" || event.defaultPrevented) return;
    if (standing.id !== null || standing.file) location.hash = ALL;
    else if (search.value) (search.value = ""), show();
  }
  addEventListener("keydown", escape);

  return {
    element: el("div", { class: "page now" },
      el("header", {}, el("h1", {}, "Now"), summary),
      agents,
      el("section", { class: "sheet memory", "aria-label": "Your memory" },
        el("div", { class: "map" },
          el("header", {}, el("div", {}, el("h2", {}, "Your memory"), hint), back, all, el("label", { class: "search" }, icon("search"), search)),
          map.stage, map.legend),
        el("div", { class: "beside" }, list))),
    update(next) {
      state = next;
      const visits = next.team.busy.filter(isAtWork);
      const working = next.agents.filter((agent) => agent.working).length + visits.length;
      summary.replaceChildren(working ? `${counted(working, "agent")} working` : "No agent is working");
      agents.replaceChildren(...visits.map((line) => visitCard(line, readTeam)), ...next.agents.map(agentCard), ...(visits.length || next.agents.length ? [] : [nobody()]));
      map.update(next);
      quiet.update(next);
      show();
    },
    go(id, _project, file) {
      standing = { id, file };
      const address = id !== null ? `${ALL}/${id}` : file ? fileAddress(file) : "";
      if (!address) walked.length = 0;
      else if (walked.at(-2) === address) walked.pop();
      else if (walked.at(-1) !== address) walked.push(address);
      map.stand(standing);
      list.scrollTop = 0;
      show();
    },
    leave: () => removeEventListener("keydown", escape),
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
