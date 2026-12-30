/** The chats: those that are open, those from before, and the one you are in. */

import { composer, modePicker, usualMode } from "./composer.js";
import { conversationView } from "./conversation.js";
import { day, el, icon, projectName, say } from "./dom.js";
import { change } from "./server.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").ChatSummary} ChatSummary */
/** @typedef {import("./types").SessionSummary} SessionSummary */

const STATES = { idle: "Your turn", working: "Working", waiting: "Needs you" };
const SHOWN = 40; // earlier chats; the rest can be found by typing
const OTHER = "other";

/** @returns {import("./types").View} */
export function chatView() {
  /** @type {State | null} */
  let state = null;
  /** @type {string | null} */
  let open = null;
  let project = "";
  /** @type {ReturnType<typeof conversationView> | null} */
  let conversation = null;
  let listed = "";

  const find = el("input", { type: "search", placeholder: "Find a chat", "aria-label": "Find a chat", input: () => list() });
  const rows = el("div", { class: "rows" });
  const pane = el("section", { class: "card chat", "aria-label": "Conversation" });
  const start = newChat();
  const element = el("div", { class: "page chats" },
    el("section", { class: "card finder", "aria-label": "Chats" },
      el("a", { class: "new", href: "#/chat" }, icon("add"), "New chat"),
      el("label", { class: "search" }, icon("search"), find),
      rows),
    pane);

  function list() {
    if (!state) return;
    const wanted = find.value.trim().toLowerCase();
    const fits = (/** @type {string} */ name, /** @type {string} */ folder) => `${name} ${projectName(folder)}`.toLowerCase().includes(wanted);
    const here = new Set(state.chats.map((chat) => chat.session));
    const chats = state.chats.filter((chat) => fits(chat.name, chat.folder));
    const earlier = state.sessions.filter((session) => !here.has(session.id) && fits(session.name, session.project)).slice(0, SHOWN);
    const now = JSON.stringify([open, wanted, chats, earlier]);
    if (now === listed) return; // a row that stays keeps its focus
    listed = now;
    rows.replaceChildren(
      ...chats.map(openRow),
      ...(earlier.length ? [el("h2", {}, "Earlier"), ...earlier.map(earlierRow)] : []),
      ...(chats.length + earlier.length ? [] : [el("p", { class: "hint" }, wanted ? "Nothing matches." : "Your chats will be listed here.")]));
  }

  /** @param {ChatSummary} chat */
  function openRow(chat) {
    return el("a", { class: "row", href: `#/chat/${chat.id}`, "aria-current": chat.id === open ? "true" : undefined },
      el("i", { class: `dot ${chat.state}` }), el("span", { class: "name" }, chat.name),
      el("span", { class: "meta" }, `${STATES[chat.state]}, ${projectName(chat.folder)}`));
  }

  /** @param {SessionSummary} session */
  function earlierRow(session) {
    return el("button", { type: "button", class: "row", click: () => void continueSession(session.id) },
      el("i", { class: "dot none" }), el("span", { class: "name" }, session.name),
      el("span", { class: "meta" }, `${projectName(session.project)}, ${day(session.last_at)}`));
  }

  /** The list hears from the open chat first, and from the program a moment later. @param {ChatSummary} chat */
  function told(chat) {
    if (!state) return;
    const known = state.chats.some(({ id }) => id === chat.id);
    state = { ...state, chats: known ? state.chats.map((old) => (old.id === chat.id ? chat : old)) : [chat, ...state.chats] };
    list();
  }

  function show() {
    conversation?.leave();
    conversation = open ? conversationView(open, told) : null;
    pane.replaceChildren(...(conversation ? conversation.parts : start.parts));
    if (!conversation) start.focus();
  }

  return {
    element,
    update(next) {
      state = next;
      list();
      start.offer(projectsOf(next), project);
    },
    go(id, wanted) {
      if (wanted) project = wanted;
      const changed = id !== open || !pane.firstChild;
      open = id;
      element.classList.toggle("opened", id !== null);
      if (changed) show();
      list();
      if (state) start.offer(projectsOf(state), project);
    },
    leave: () => conversation?.leave(),
  };
}

/** Go on with an earlier conversation, wherever it was held. @param {string} session */
export async function continueSession(session) {
  try {
    const chat = /** @type {ChatSummary} */ (await change("chat/continue", { session, mode: usualMode() }));
    location.hash = `#/chat/${chat.id}`;
  } catch (error) {
    say(error);
  }
}

/** Those worked on last come first. @param {State} state */
function projectsOf(state) {
  const latest = [...state.sessions, ...state.work.threads].sort((a, b) => b.last_at - a.last_at);
  return [...new Set(latest.map((work) => work.project))];
}

function newChat() {
  let offered = "";
  let chosen = ""; // by hand, so it has to stay
  const projects = el("select", { "aria-label": "Project", change: () => {
    chosen = projects.value;
    showFolder();
  } });
  const folder = el("input", { type: "text", placeholder: "The whole path, such as D:/projects/shop", "aria-label": "Folder", hidden: true });
  const showFolder = () => {
    folder.hidden = projects.value !== OTHER;
    if (!folder.hidden) folder.focus();
  };
  const mode = modePicker(usualMode(), () => {});
  const box = composer("What do you want to do?", async (text) => {
    const where = projects.value === OTHER ? folder.value.trim() : projects.value;
    if (!where) throw new Error("Choose a project first.");
    const chat = /** @type {ChatSummary} */ (await change("chat/start", { folder: where, mode: mode.value, text }));
    location.hash = `#/chat/${chat.id}`;
  });
  return {
    parts: [el("div", { class: "start" },
      el("h1", {}, "New chat"),
      el("p", { class: "lead" }, "Claude starts out knowing how you like to work, and what you left open in the project."),
      el("div", { class: "where" }, projects, folder, mode),
      box.element)],
    focus: box.focus,
    /** @param {string[]} names @param {string} wanted */
    offer(names, wanted) {
      const now = JSON.stringify([names, wanted]);
      if (now === offered) return; // a list that is open would close
      if (offered && JSON.parse(offered)[1] !== wanted) chosen = "";
      offered = now;
      const picked = chosen || wanted;
      projects.replaceChildren(...names.map((name) => el("option", { value: name }, projectName(name))), el("option", { value: OTHER }, "Another folder…"));
      projects.value = names.includes(picked) || picked === OTHER ? picked : (names[0] ?? OTHER);
      folder.hidden = projects.value !== OTHER;
    },
  };
}
