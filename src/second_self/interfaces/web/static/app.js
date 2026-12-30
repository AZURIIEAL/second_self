/** Start the page: choose what to show, and keep it up to date. */

import { developerView } from "./developer.js";
import { el, icon, say } from "./dom.js";
import { memoriesView } from "./memories.js";
import { nowView } from "./now.js";
import { ask } from "./server.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").View} View */

const AGENTS_EVERY = 2000; // milliseconds
const WORK_EVERY = 10000; // reading new history takes longer, and changes less
const OPEN_EVERY = 30000; // this asks git about every project
const PAGES = /** @type {const} */ ([["now", "Now"], ["memories", "Memories"], ["you", "About you"]]);

const main = /** @type {HTMLElement} */ (document.querySelector("main"));
const theme = /** @type {HTMLButtonElement} */ (document.querySelector("#theme"));
const links = PAGES.map(([page, name]) => el("a", { href: `#/${page}` }, icon(page), name));
document.querySelector(".pages")?.append(...links);

/** @type {State} */
let state = { work: { current: null, threads: [] }, agents: [], open: { ends: [], own_commits: [] } };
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
  view?.update(state);
}

const readAgents = async () => learn({ agents: /** @type {State["agents"]} */ (await ask("agents")) });
const readWork = async () => learn({ work: /** @type {State["work"]} */ (await ask("work")) });
const readOpen = async () => learn({ open: /** @type {State["open"]} */ (await ask("open")) });

function show() {
  const [path = "", query = ""] = location.hash.replace(/^#\//, "").split("?");
  const [page = "", id = null] = path.split("/");
  const project = new URLSearchParams(query).get("project") ?? "";
  if (page !== shown) {
    shown = page;
    view = page === "memories" ? memoriesView(readWork) : page === "you" ? developerView() : nowView(readOpen);
    main.replaceChildren(view.element);
    if (known) view.update(state);
  }
  view?.go?.(id, project);
  for (const [n, link] of links.entries()) link.toggleAttribute("aria-current", PAGES[n]?.[0] === (page || "now"));
}

/** Repeat for as long as somebody looks. @param {() => Promise<void>} read @param {number} every */
async function follow(read, every) {
  for (;;) {
    let wait = every;
    if (!document.hidden) {
      try {
        await read();
        lost = false;
      } catch (error) {
        if (!lost) say(error instanceof TypeError ? "Second Self has stopped. Start it again with: second-self ui" : error);
        lost = true;
        wait = Math.min(every, 2000);
      }
    }
    await new Promise((done) => setTimeout(done, wait));
  }
}

function nameTheme() {
  const dark = matchMedia("(prefers-color-scheme: dark)").matches;
  const now = document.documentElement.dataset.theme ?? (dark ? "dark" : "light");
  theme.replaceChildren(icon("theme"), now === "dark" ? "Light mode" : "Dark mode");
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
void follow(readWork, WORK_EVERY);
void follow(readAgents, AGENTS_EVERY);
void follow(readOpen, OPEN_EVERY);
