/** One line of the log: a question between your agent and the agent of somebody else, or something else that happened. */

import { clock, counted, ago, el, icon, projectName, say } from "./dom.js";
import { markdown } from "./markdown.js";
import { change } from "./server.js";
import { agentMark } from "./states.js";

/** @typedef {import("./types").LogLine} LogLine */
/** @typedef {() => Promise<void>} Refresh */

const REFUSED = /** @type {Record<string, string>} */ ({
  locked: "Refused, it is locked", unknown: "Refused, no such project", "no branch": "Refused, no such branch", limit: "Refused, too many today",
  busy: "Refused, too busy", nobody: "Refused, you answer nobody", "not let in": "Refused, not let in", declined: "You did not answer",
});

/** @param {LogLine} line */
export const isAtWork = (line) => line.state === "working" && line.direction === "in";
/** @param {LogLine} line */
export const needsYou = (line) => line.direction === "in" && (line.state === "unsure" || line.state === "prepared");
/** @param {LogLine} line */
export const keyOf = (line) => line.id || `${line.at} ${line.kind} ${line.person}`;

/** @param {string} what @param {Record<string, string | boolean>} given @param {Refresh} refresh @returns {Promise<boolean>} whether it worked */
export async function act(what, given, refresh) {
  try {
    await change(what, given);
    return true;
  } catch (error) {
    say(error);
    return false;
  } finally {
    await refresh().catch(say);
  }
}

/** @param {LogLine} line @param {boolean} open @param {(open: boolean) => void} toggled @param {Refresh} refresh */
export function logRow(line, open, toggled, refresh) {
  if (line.kind === "looked" && line.looked.length > 0) return visitRow(line, open, toggled);
  if (line.kind !== "question") return el("li", { class: "event" }, icon(happened(line)[0]), el("p", {}, happened(line)[1]), since(line.at));
  const who = line.direction === "out" ? `You asked ${line.person}` : `${line.person} asked you`;
  const box = el("details", { open },
    el("summary", {}, markOf(line),
      el("span", { class: "what" },
        el("span", { class: "meta" }, el("strong", {}, who), ` about ${projectName(line.project)}`, line.branch && `, branch ${line.branch}`),
        el("span", { class: "name" }, line.question)),
      el("span", { class: "end" }, el("span", { class: needsYou(line) ? "how needs" : "how" }, ending(line)), since(line.at)),
      icon("unfold")),
    el("div", { class: "told" }, ...inside(line, refresh)));
  box.addEventListener("toggle", () => toggled(box.open));
  return el("li", { class: line.state }, box);
}

/** Somebody looked around: one line for the whole visit, with what they read. @param {LogLine} line @param {boolean} open @param {(open: boolean) => void} toggled */
function visitRow(line, open, toggled) {
  const mark = icon("look");
  mark.classList.add("mark");
  const box = el("details", { open },
    el("summary", {}, mark,
      el("span", { class: "what" }, el("span", { class: "meta" }, el("strong", {}, `${line.person} looked at your work`)), el("span", { class: "name" }, `The map, and ${counted(line.looked.length, "chat")}`)),
      el("span", { class: "end" }, el("span", { class: "how" }, line.state === "working" ? "Looking now" : "Looked"), since(line.at)),
      icon("unfold")),
    el("div", { class: "told" }, el("section", {}, el("h4", {}, "Chats they opened"), el("ul", { class: "looked" }, ...line.looked.map((what) => el("li", {}, what))))));
  box.addEventListener("toggle", () => toggled(box.open));
  return el("li", {}, box);
}

/** @param {number} at */
const since = (at) => el("time", { "data-at": at, title: clock(at) }, ago(at));

/** @param {LogLine} line */
function markOf(line) {
  if (line.state === "working") return agentMark("working");
  if (needsYou(line)) return agentMark("waiting");
  if (line.state === "waiting") return agentMark("idle");
  const drawn = icon(line.state === "answered" ? "done" : line.state === "stopped" ? "stop" : line.why === "locked" ? "lock" : "close");
  drawn.classList.add("mark");
  return drawn;
}

/** @param {LogLine} line How it stands, in a few words. */
function ending(line) {
  const out = line.direction === "out";
  switch (line.state) {
    case "working": return out ? "Asking" : "Answering";
    case "answered": return line.correction ? "Corrected" : line.by_hand ? "Answered by you" : "Answered";
    case "waiting": return `Up to ${line.person}`;
    case "refused": return out ? "Refused" : REFUSED[line.why] ?? "Refused";
    case "stopped": return out ? "Stopped by them" : "Stopped";
    case "failed": return out ? "No answer" : "Failed";
    default: return "Needs you";
  }
}

/** @param {LogLine} line @param {Refresh} refresh @returns {(Node | string | false)[]} */
function inside(line, refresh) {
  const out = line.direction === "out";
  const looked = line.looked.length > 0 && el("section", {}, el("h4", {}, line.state === "working" ? "Looked at so far" : "What it looked at"), el("ul", { class: "looked" }, ...line.looked.map((what) => el("li", {}, what))));
  if (line.state === "working") {
    return [
      el("p", { class: "doing" }, icon("arrow"), el("span", {}, line.doing || (out ? `Waiting for the agent of ${line.person}` : "Starting"))),
      looked,
      !out && el("div", { class: "actions" }, stopButton(line, refresh)),
    ];
  }
  const cost = [
    line.seconds >= 1 && counted(Math.round(line.seconds), "second"), line.tokens > 0 && `about ${line.tokens.toLocaleString("en-GB")} tokens of your plan`,
    line.held > 0 && `${counted(line.held, "key")} left out`,
  ].filter(Boolean).join(", ");
  return [
    line.answer && said(titleOf(line), line.answer),
    line.correction && said(out ? `${line.person} says that was wrong. This is right` : "You said that was wrong, and this is right", line.correction),
    line.state === "stopped" && el("p", { class: "hint" }, out ? `${line.person} stopped it before there was an answer.` : `It was stopped before there was an answer. That is all ${line.person} was told.`),
    line.state === "failed" && el("p", { class: "hint" }, line.why || "It could not finish.", !out && ` ${line.person} was only told that there is no answer.`),
    looked,
    needsYou(line) && answerForm(line, refresh),
    !out && line.state === "answered" && !line.correction && correctionForm(line, refresh),
    (cost || (line.thread && !out)) && el("p", { class: "meta" }, cost && `${cost[0]?.toUpperCase()}${cost.slice(1)}. `, line.thread && !out && el("a", { href: `#/memories/${line.thread}` }, "Open the memory it used")),
  ].filter((part) => part !== "" && part !== null);
}

/** @param {LogLine} line */
function titleOf(line) {
  if (line.state === "refused") return line.direction === "out" ? "What you were told" : `What ${line.person}'s agent was told`;
  if (line.state === "prepared") return "What your agent would answer. Nothing went out yet";
  if (line.state === "unsure") return "What your agent said";
  if (line.direction === "out") return `What came from ${line.person}`;
  return line.by_hand ? "What you answered" : "What your agent answered";
}

/** @param {string} title @param {string} text */
const said = (title, text) => el("section", {}, el("h4", {}, title), el("div", { class: "agent-said" }, ...markdown(text)));

/** @param {LogLine} line @param {Refresh} refresh */
export function stopButton(line, refresh) {
  return el("button", { type: "button", click: () => void act("team/stop", { id: line.id }, refresh) }, icon("stop"), "Stop");
}

/** What the agent prepared can go out as it is, or changed. @param {LogLine} line @param {Refresh} refresh */
function answerForm(line, refresh) {
  const decline = () => el("button", { type: "button", click: () => void act("team/decline", { id: line.id }, refresh) }, "Do not answer");
  const send = (/** @type {string} */ text) => act("team/send", { id: line.id, text }, refresh);
  if (line.state === "unsure") return writing(`Tell ${line.person}'s agent yourself`, "", "Send", send, decline());
  const form = writing("Your answer", line.answer, "Send", send, decline());
  form.hidden = true;
  const ready = el("div", { class: "actions" },
    el("button", { type: "button", class: "main", click: () => void send(line.answer) }, "Send it"),
    el("button", { type: "button", click: () => reveal(form, ready) }, "Change it first"), decline());
  return el("div", {}, ready, form);
}

/** @param {LogLine} line @param {Refresh} refresh */
function correctionForm(line, refresh) {
  const form = writing("What is right?", "", "Send", (text) => act("team/correct", { id: line.id, text }, refresh));
  form.hidden = true;
  const start = el("button", { type: "button", class: "plain", click: () => reveal(form, start) }, "That was wrong");
  return el("div", {}, start, form);
}

/** @param {HTMLElement} form @param {HTMLElement} instead what it takes the place of */
function reveal(form, instead) {
  [form.hidden, instead.hidden] = [false, true];
  form.querySelector("textarea")?.focus();
}

/** @param {string} label @param {string} text @param {string} name @param {(text: string) => Promise<boolean>} send @param {...HTMLElement} others */
function writing(label, text, name, send, ...others) {
  const field = el("textarea", { "aria-label": label, placeholder: label, rows: 3, maxlength: 20000 });
  field.value = text;
  const button = el("button", { type: "submit", class: "main" }, name);
  const form = el("form", { class: "writing" }, field, el("div", { class: "actions" }, button, ...others));
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const written = field.value.trim();
    if (!written) return field.focus();
    button.disabled = true;
    void send(written).finally(() => (button.disabled = false));
  });
  return form;
}

/** What happened besides questions, with its icon. @param {LogLine} line @returns {[Parameters<typeof icon>[0], string]} */
function happened({ kind, person, project, detail }) {
  switch (kind) {
    case "looked": return ["look", `${person} looked at your map`];
    case "chats shared": return ["chat", "You let your group read your chats"];
    case "chats closed": return ["chat", "You stopped sharing your chats"];
    case "locked": return ["lock", `You locked ${projectName(project)}`];
    case "unlocked": return ["unlock", `You unlocked ${projectName(project)}`];
    case "started": return ["team", `You started ${detail}`];
    case "left": return ["back", `You left ${detail}`];
    case "invited": return ["team", "You made a code to invite somebody"];
    case "taken back": return ["close", "You took the code back"];
    case "joined": return ["team", person ? `${person} joined with your code` : `You joined ${detail}`];
    case "introduced": return ["question", `${detail} invited ${person}, who waits for your yes`];
    case "let in": return ["done", `You let ${person} in`];
    case "removed": return ["close", `You removed ${person}`];
    case "removed you": return ["close", `${person} left, or removed you`];
    case "rule": return ["rename", `You changed the rules: ${RULES_SAID[detail] ?? detail}`];
    default: return ["question", kind];
  }
}

const RULES_SAID = /** @type {Record<string, string>} */ ({ itself: "your agent answers by itself", ask: "your agent asks you first", off: "your agent answers nobody" });
