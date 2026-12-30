/** Show one entry of a conversation. */

import { el, icon } from "./dom.js";
import { markdown } from "./markdown.js";
import { stepMark } from "./states.js";

/** @typedef {import("./types").ChatEntry} ChatEntry */
/** @typedef {import("./types").ChatQuestion} ChatQuestion */
/** @typedef {(what: string, given?: Record<string, string | boolean | Record<string, string>>) => Promise<boolean>} Act */

const ENDED = { running: "at work", done: "done", failed: "did not work", stopped: "stopped" };

/** @param {ChatEntry} entry @param {Act} act @returns {HTMLElement} */
export function entryElement(entry, act) {
  switch (entry.kind) {
    case "said":
      return el("li", {}, el("div", { class: "you" }, entry.text));
    case "answer":
      return el("li", {}, el("div", { class: "agent-said" }, ...markdown(entry.text)));
    case "note":
      return el("li", { class: "noted" }, entry.text);
    case "step":
      return step(entry);
    case "request":
      return entry.state === "open" ? request(entry, act) : decided(entry);
  }
}

/** @param {ChatEntry} entry */
function step(entry) {
  const state = /** @type {keyof typeof ENDED} */ (entry.state);
  // A step that is done says so with its mark alone. The others are worth a word.
  const how = el("span", { class: state === "done" ? "unseen" : `how ${state}` }, ENDED[state]);
  const line = [stepMark(state), el("span", { class: "name" }, entry.title), ...counts(entry), how];
  const more = [entry.detail && el("pre", {}, el("code", {}, entry.detail)), entry.lines.length > 0 && diff(entry.lines), entry.output && el("pre", { class: "output" }, el("code", {}, entry.output))];
  const inside = more.some(Boolean) ? el("details", {}, el("summary", {}, ...line, icon("unfold")), ...more) : el("div", { class: "plain" }, ...line);
  return el("li", { class: "step" }, inside);
}

/** @param {ChatEntry} entry */
const counts = ({ added, removed }) => [
  added > 0 && el("span", { class: "added" }, `+${added}`),
  removed > 0 && el("span", { class: "removed" }, `−${removed}`),
];

/** @param {string[]} lines */
function diff(lines) {
  const named = { "+": "added", "-": "removed" };
  return el("pre", { class: "diff" }, ...lines.map((line) => el("span", { class: named[/** @type {"+" | "-"} */ (line[0])] ?? "same" }, `${line}\n`)));
}

/** A request that waits. @param {ChatEntry} entry @param {Act} act */
function request(entry, act) {
  const answer = { request: entry.request };
  if (entry.questions.length > 0) return questions(entry, act);
  const instead = el("input", { type: "text", placeholder: "What should it do instead?", "aria-label": "What should it do instead? You can leave this empty." });
  const refuse = () => void act("refuse", { ...answer, why: instead.value.trim() });
  instead.addEventListener("keydown", (event) => event.key === "Enter" && refuse());
  const no = el("div", { class: "instead" }, el("button", { type: "button", click: refuse }, entry.text ? "Not yet" : "No"), instead);
  if (entry.text) {
    /** Leaving the plan has to come first, because that sets a mode of its own. @param {string} mode */
    const go = async (mode) => {
      if (await act("allow", { ...answer, remember: false })) await act("mode", { mode });
    };
    return card(entry.title, el("div", { class: "agent-said" }, ...markdown(entry.text)),
      el("div", { class: "actions" },
        el("button", { type: "button", class: "main", click: () => void go("auto") }, "Go ahead"),
        el("button", { type: "button", click: () => void go("ask") }, "Go ahead, but ask me first")),
      no);
  }
  const allow = (/** @type {boolean} */ remember) => void act("allow", { ...answer, remember });
  return card(`May Claude do this? ${entry.title}`,
    entry.detail && el("pre", {}, el("code", {}, entry.detail)),
    entry.lines.length > 0 && diff(entry.lines),
    el("div", { class: "actions" },
      el("button", { type: "button", class: "main", click: () => allow(false) }, "Yes"),
      entry.can_remember && el("button", { type: "button", click: () => allow(true) }, "Yes, and do not ask again in this chat")),
    no);
}

/** @param {ChatEntry} entry @param {Act} act */
function questions(entry, act) {
  const asked = entry.questions.map((question, n) => questionPart(question, `${entry.request}-${n}`));
  const send = el("button", { type: "submit", class: "main", disabled: true }, "Answer");
  const form = el("form", {},
    ...asked.map((part) => part.element),
    el("div", { class: "actions" }, send, el("button", { type: "button", click: () => void act("refuse", { request: entry.request, why: "they do not want to answer this" }) }, "Skip")));
  form.addEventListener("input", () => { send.disabled = asked.some((part) => !part.answer()); });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const answers = Object.fromEntries(entry.questions.map((question, n) => [question.text, asked[n]?.answer() ?? ""]));
    void act("allow", { request: entry.request, answers, remember: false });
  });
  return card(entry.title, form);
}

/** @param {ChatQuestion} question @param {string} name */
function questionPart(question, name) {
  const type = question.several ? "checkbox" : "radio";
  const picks = question.options.map((option) => ({ option, input: el("input", { type, name, value: option.label }) }));
  const own = el("input", { type: "text", placeholder: "Something else", "aria-label": `Your own answer to: ${question.text}` });
  if (!question.several) {
    own.addEventListener("input", () => own.value.trim() && picks.forEach(({ input }) => { input.checked = false; }));
    picks.forEach(({ input }) => input.addEventListener("input", () => { own.value = ""; }));
  }
  return {
    element: el("fieldset", {}, el("legend", {}, question.text),
      ...picks.map(({ option, input }) => el("label", { class: "option" }, input, el("span", {}, el("strong", {}, option.label), option.about && el("span", { class: "meta" }, option.about)))),
      own),
    answer: () => [...picks.filter(({ input }) => input.checked).map(({ option }) => option.label), own.value.trim()].filter(Boolean).join(", "),
  };
}

/** What is left of a request once it was decided. What was allowed shows as a step. @param {ChatEntry} entry */
function decided(entry) {
  if (entry.questions.some((question) => question.picked)) {
    return el("li", {}, ...entry.questions.map((question) => el("div", { class: "decision" }, el("p", {}, question.text), el("p", {}, el("strong", {}, `You picked: ${question.picked}`)))));
  }
  if (entry.text) return el("li", {}, el("div", { class: "agent-said" }, ...markdown(entry.text)));
  return el("li", { hidden: true });
}

/** @param {string} title @param {...import("./dom.js").Child} inside */
function card(title, ...inside) {
  return el("li", {}, el("section", { class: "request", "aria-label": title }, el("h3", {}, title), ...inside));
}
