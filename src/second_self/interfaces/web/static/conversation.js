/** One open chat: it follows what happens, and shows it while it happens. */

import { composer, modePicker } from "./composer.js";
import { el, icon, projectName, say } from "./dom.js";
import { entryElement } from "./entries.js";
import { Refused, ask, change } from "./server.js";
import { NAMES, agentMark } from "./states.js";

/** @typedef {import("./types").ChatNews} ChatNews */
/** @typedef {import("./types").ChatSummary} ChatSummary */

const BREATH = 80; // milliseconds between two looks: an answer that is being written changes all the time
const BUSY = { idle: "", working: "Claude is working", waiting: "Claude waits for your answer" };
const NEAR = 80; // pixels from the end that still count as reading along
/** What was typed in a chat but not sent. @type {Map<string, string>} */
const drafts = new Map();

/** @param {string} id @param {(chat: ChatSummary) => void} told hears how the chat is, sooner than anybody else */
export function conversationView(id, told) {
  const leaving = new AbortController();
  const act = async (/** @type {string} */ what, /** @type {Record<string, string | boolean | Record<string, string>>} */ given = {}) => {
    try {
      await change(`chat/${what}`, { id, ...given });
      return true;
    } catch (error) {
      say(error);
      return false;
    }
  };
  /** @type {Map<number, HTMLElement>} */
  const shown = new Map();
  const title = el("h1", {});
  const meta = el("p", { class: "meta" });
  const mode = modePicker("auto", (picked) => void act("mode", { mode: picked }));
  const stop = el("button", { type: "button", hidden: true, click: () => void act("stop") }, icon("stop"), "Stop");
  const close = el("button", { type: "button", title: "Take it off the list. You can continue it later.", click: async () => {
    if (await act("close")) location.hash = "#/chat";
  } }, icon("close"), "Close");
  const talk = el("ol", { class: "talk" });
  const busy = el("p", { class: "busy", role: "status" });
  const scroll = el("div", { class: "scroll", tabindex: 0, role: "region", "aria-label": "What was said" }, talk, busy);
  const box = composer("Say something", (text) => change("chat/say", { id, text }), drafts.get(id));
  const parts = [
    el("header", {},
      el("a", { class: "back", href: "#/chat" }, icon("back"), "All chats"),
      el("div", { class: "title" }, title, meta),
      el("div", { class: "actions" }, mode, stop, close)),
    scroll,
    box.element,
  ];

  /** @param {ChatNews} news */
  function show({ chat, entries }) {
    const atEnd = scroll.scrollHeight - scroll.scrollTop - scroll.clientHeight < NEAR || shown.size === 0;
    for (const entry of entries) {
      const before = shown.get(entry.number);
      const now = entryElement(entry, act);
      const unfolded = before?.querySelector("details")?.open;
      const details = now.querySelector("details");
      if (unfolded && details) details.open = true;
      if (before) before.replaceWith(now);
      else talk.append(now);
      shown.set(entry.number, now);
    }
    title.textContent = chat.name;
    const how = `, ${projectName(chat.folder)}`;
    if (meta.textContent !== NAMES[chat.state] + how) meta.replaceChildren(el("strong", {}, NAMES[chat.state]), how);
    meta.title = chat.folder;
    if (document.activeElement !== mode) mode.value = chat.mode;
    stop.hidden = chat.state === "idle";
    told(chat);
    if (busy.textContent !== BUSY[chat.state]) busy.replaceChildren(...(chat.state === "idle" ? [] : [agentMark(chat.state), BUSY[chat.state]]));
    if (atEnd) scroll.scrollTop = scroll.scrollHeight;
  }

  async function follow() {
    let since = 0;
    while (!leaving.signal.aborted) {
      let wait = BREATH;
      try {
        const news = /** @type {ChatNews} */ (await ask("chat", { id, since: String(since) }, leaving.signal));
        if (news.version !== since) show(news);
        since = news.version;
      } catch (error) {
        if (leaving.signal.aborted) return;
        if (error instanceof Refused) {
          for (const part of parts.slice(1)) part.remove();
          parts[0]?.after(el("p", { class: "hint empty" }, error.message));
          return;
        }
        wait = 2000; // the program does not answer; the rest of the page says so
      }
      await new Promise((done) => setTimeout(done, wait));
    }
  }

  void follow();
  box.focus();
  return {
    parts,
    leave() {
      drafts.set(id, box.text());
      leaving.abort();
    },
  };
}
