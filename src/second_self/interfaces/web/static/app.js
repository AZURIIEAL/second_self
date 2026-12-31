/** Start the page: choose what to show, and keep it up to date. */

import { chatView } from "./chat.js";
import { developerView } from "./developer.js";
import { el, icon, say } from "./dom.js";
import { memoriesView } from "./memories.js";
import { NOTHING } from "./nothing.js";
import { nowView } from "./now.js";
import { personView } from "./person.js";
import { isAtWork } from "./questions.js";
import { Refused, ask } from "./server.js";
import { agentMark } from "./states.js";
import { teamView } from "./team.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").View} View */

const AGENTS_EVERY = 2000; // milliseconds
const WORK_EVERY = 10000; // reading new history takes longer, and changes less
const OPEN_EVERY = 30000; // this asks git about every project
const TEAM_EVERY = 2000;
const WHILE_ANSWERING = 700; // so that every step of an answer can be seen
const PAGES = /** @type {const} */ ([["now", "Now"], ["chat", "Chat"], ["memories", "Memories"], ["team", "Team"], ["you", "About you"]]);

const main = /** @type {HTMLElement} */ (document.querySelector("main"));
const theme = /** @type {HTMLButtonElement} */ (document.querySelector("#theme"));
const links = PAGES.map(([page, name]) => el("a", { href: `#/${page}` }, icon(page), el("span", {}, name)));
document.querySelector(".pages")?.append(...links);
document.querySelector(".local")?.prepend(icon("lock"));

/** @type {State} */
let state = NOTHING;
let known = false;
let lost = false;
/** @type {View | null} */
let view = null;
/** @type {string | null} */
let shown = null;

/** @param {Partial<State>} news */
function learn(news) {
  // What did not change stays the same object, so that a page can leave it alone.
  const changed = Object.entries(news).filter(([part, found]) => JSON.stringify(found) !== JSON.stringify(state[/** @type {keyof State} */ (part)]));
  if (known && changed.length === 0) return;
  known = true;
  state = { ...state, ...Object.fromEntries(changed) };
  const waiting = state.chats.filter((chat) => chat.state === "waiting").length + state.team.waiting;
  document.title = waiting ? `(${waiting}) Second Self` : "Second Self";
  signalTeam();
  view?.update(state);
}

/** That somebody is asking, or that a question needs you, is seen from every page. */
function signalTeam() {
  const link = links[PAGES.findIndex(([page]) => page === "team")];
  const how = state.team.busy.some(isAtWork) ? "working" : state.team.waiting ? "waiting" : "";
  if (link && link.dataset.how !== how) {
    link.dataset.how = how;
    link.querySelector(".mark")?.remove();
    if (how) link.append(agentMark(how));
  }
  const local = /** @type {HTMLElement | null} */ (document.querySelector(".local"));
  if (!local) return;
  local.title = state.team.group ? `Your memory is kept on this computer. What you say in a chat goes to Claude, and your group can see your open projects${state.team.group.shares_chats ? " and read your chats there" : ", but not read your chats"}.` : "Your memory stays on this computer. Only what you say in a chat goes to Claude.";
  local.lastElementChild?.replaceChildren(local.title); // the sign alone is left in a narrow window
}

async function readAgents() {
  const [chats, agents] = await Promise.all([ask("chats"), ask("agents")]);
  learn({ chats: /** @type {State["chats"]} */ (chats), agents: /** @type {State["agents"]} */ (agents) });
}
async function readWork() {
  const work = /** @type {State["work"]} */ (await ask("work")); // this reads new history, which everything else is made from
  // The ties are the largest answer of all, and they only change when the work does.
  const same = JSON.stringify(work) === JSON.stringify(state.work);
  const [sessions, tied] = await Promise.all([ask("sessions"), same ? state.tied : ask("ties")]);
  learn({ work, sessions: /** @type {State["sessions"]} */ (sessions), tied: /** @type {State["tied"]} */ (tied) });
}
const readTeam = async () => learn({ team: /** @type {State["team"]} */ (await ask("team")) });
const readOpen = async () => learn({ open: /** @type {State["open"]} */ (await ask("open")) });

function show() {
  const [path = "", query = ""] = location.hash.replace(/^#\//, "").split("?");
  const [page = "", id = null, ...rest] = path.split("/");
  const person = page === "team" ? id : null;
  const screen = person ? `${page}/${person}` : page;
  const given = new URLSearchParams(query);
  if (screen !== shown) {
    shown = screen;
    view?.leave?.();
    view = page === "memories" ? memoriesView(readWork) : page === "you" ? developerView() : person ? personView(person) : page === "team" ? teamView(readTeam) : page === "chat" ? chatView() : nowView(readOpen, readWork, readTeam);
    main.replaceChildren(view.element);
    if (known) view.update(state);
  }
  view?.go?.(person ? rest.join("/") || null : id, given.get("project") ?? "", given.get("file") ?? "");
  for (const [n, link] of links.entries()) link.toggleAttribute("aria-current", PAGES[n]?.[0] === (page || "now"));
}

/** Repeat for as long as somebody looks. @param {() => Promise<void>} read @param {() => number} pause */
async function follow(read, pause) {
  for (;;) {
    let wait = pause();
    if (!document.hidden) {
      try {
        await read();
        lost = false;
        wait = pause(); // what was just read can change it
      } catch (error) {
        if (error instanceof Refused && error.status === 401) return lockedOut();
        if (!lost) say(error instanceof TypeError ? "Second Self has stopped. Start it again with: second-self ui" : error);
        lost = true;
        wait = Math.min(wait, 2000);
      }
    }
    await new Promise((done) => setTimeout(done, wait));
  }
}

/** Every start of the program has its own key, so a page from before cannot be used any more. */
function lockedOut() {
  view?.leave?.();
  main.replaceChildren(el("div", { class: "page locked" }, el("div", {},
    el("h1", {}, "This page is from an earlier start"),
    el("p", { class: "lead" }, "To keep other programs out, it only works when Second Self opens it. Run this:"),
    el("pre", {}, el("code", {}, "second-self ui")))));
}

function nameTheme() {
  const dark = matchMedia("(prefers-color-scheme: dark)").matches;
  const now = document.documentElement.dataset.theme ?? (dark ? "dark" : "light");
  theme.replaceChildren(icon("theme"), el("span", {}, now === "dark" ? "Light mode" : "Dark mode"));
  return now;
}
theme.addEventListener("click", () => {
  const next = nameTheme() === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  localStorage.setItem("theme", next);
  nameTheme();
});

nameTheme();
addEventListener("hashchange", show);
show();
setInterval(() => known && !document.hidden && view?.update(state), 30000); // "5 min" becomes "6 min"
void follow(readWork, () => WORK_EVERY);
void follow(readAgents, () => AGENTS_EVERY);
void follow(readOpen, () => OPEN_EVERY);
void follow(readTeam, () => (state.team.busy.length ? WHILE_ANSWERING : TEAM_EVERY));
