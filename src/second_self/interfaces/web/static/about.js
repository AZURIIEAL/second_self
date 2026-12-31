/** What stands beside the map about the work or the file you are in front of, or about what you look for. */

import { counted, el, icon, renew, say } from "./dom.js";
import { continueSession } from "./chat.js";
import { inShort } from "./layers.js";
import { markdown } from "./markdown.js";
import { fileRow, part, usedIn, workRow } from "./rows.js";
import { ask, change } from "./server.js";
import { fileName, mostUsed } from "./ties.js";

/** @typedef {import("./types").Exchange} Exchange */
/** @typedef {import("./types").SharedFile} SharedFile */
/** @typedef {import("./types").ThreadDetail} ThreadDetail */
/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./map.js").MemoryMap} MemoryMap */
/** @typedef {import("./whose.js").Friend} Friend */

const FILES = 5;
const FOUND = 30; // more than that is better looked for with one more word

/** @param {MemoryMap} map @param {() => Promise<void>} refresh reads the work again @param {Friend | null} [friend] whose work it is, if it is not your own */
export function about(map, refresh, friend = null) {
  const read = friend?.thread ?? ownThread;
  const element = el("div", { class: "picked" });
  let asked = 0;

  /** @param {ThreadSummary} thread */
  async function showWork(thread) {
    const mine = ++asked;
    try {
      const { exchanges } = friend && !friend.chats() ? { exchanges: [] } : await read(thread.id);
      if (mine === asked) renew(element, ...work(thread, exchanges));
    } catch (error) {
      if (mine === asked) renew(element, el("p", { class: "hint" }, error instanceof Error ? error.message : "That failed."));
    }
  }

  /** @param {ThreadSummary} thread @param {Exchange[]} exchanges */
  function work(thread, exchanges) {
    const outcome = exchanges.findLast((said) => said.outcome)?.outcome;
    const session = exchanges.at(-1)?.session;
    const others = map.ties.of(thread.id).flatMap(({ id, tie }) => {
      const other = map.threads.get(id);
      return other ? [workRow(other, map, and(tie.files))] : [];
    });
    return [
      el("h2", {}, thread.name),
      inShort(thread),
      outcome && el("div", { class: "came agent-said" }, ...markdown(outcome)),
      ...(friend ? lookedAt(friend, thread) : yours(thread, session)),
      part("Files it shares", filesOf(thread.id).map((file) => fileRow(file, map.whose))),
      part(`Shares files with ${others.length}`, others),
    ];
  }

  /** What you can do with your own work. @param {ThreadSummary} thread @param {string | undefined} session */
  function yours(thread, session) {
    return [
      el("div", { class: "actions" },
        session && el("button", { type: "button", class: "main", click: () => void continueSession(session) }, icon("ring"), "Continue in a chat"),
        el("button", { type: "button", click: () => void pin(thread) }, icon("pin"), thread.pinned ? "Unpin" : "Keep active")),
      el("a", { class: "go", href: `#/memories/${thread.id}` }, "Read all of it"),
    ];
  }

  /** The files that tie this work to the most other work. @param {string} id @returns {SharedFile[]} */
  function filesOf(id) {
    const paths = new Set(map.ties.of(id).flatMap(({ tie }) => tie.files.slice(0, 2)));
    return map.ties.files.filter(({ path }) => paths.has(path)).sort(mostUsed).slice(0, FILES);
  }

  /** @param {ThreadSummary} thread */
  async function pin(thread) {
    try {
      await change("pin", { id: thread.id, pinned: !thread.pinned });
      await refresh();
    } catch (error) {
      say(error);
    }
  }

  return {
    element,
    showWork,
    /** @param {SharedFile} file */
    showFile({ path, threads }) {
      asked++;
      const users = threads.flatMap((id) => map.threads.get(id) ?? []).sort((a, b) => a.quiet_for - b.quiet_for);
      renew(element, el("h2", {}, fileName(path)), el("p", { class: "path" }, path), part(usedIn(users.length), users.map((thread) => workRow(thread, map))));
    },
    /** @param {ThreadSummary[]} threads @param {SharedFile[]} files */
    showFound(threads, files) {
      asked++;
      renew(element,
        part(`${counted(threads.length, "piece")} of work found`, threads.slice(0, FOUND).map((thread) => workRow(thread, map))),
        part("Files", files.slice(0, FOUND).map((file) => fileRow(file, map.whose))),
        threads.length + files.length === 0 && el("p", { class: "hint" }, "No name of any work or file has these words."),
        (!friend || friend.chats()) && el("p", { class: "hint" }, "Looking for something that was said? ", el("a", { href: map.whose.chats }, friend ? "Chats" : "Memories"), " searches that too."));
    },
  };
}

/** @param {string} id @returns {Promise<ThreadDetail>} */
const ownThread = async (id) => /** @type {ThreadDetail} */ (await ask("thread", { id }));

/** With the work of somebody else you can do one thing: read it, if they let you. @param {Friend} friend @param {ThreadSummary} thread */
const lookedAt = (friend, thread) => [
  friend.chats() ? el("div", { class: "actions" }, el("a", { class: "button main", href: `${friend.whose.chats}/${thread.id}` }, icon("chat"), "Read this chat")) : el("p", { class: "hint" }, friend.closed),
];

/** @param {string[]} files */
const and = (files) => `${fileName(files[0] ?? "")}${files.length > 1 ? ` and ${files.length - 1} more` : ""}`;
