/** May your group read your chats, word for word? They may not, unless you switch it on. */

import { counted, el } from "./dom.js";
import { act } from "./questions.js";

/** @param {() => Promise<void>} refresh */
export function chatsSwitch(refresh) {
  let on = false;
  const word = el("span", { class: "how" });
  const what = el("p", { class: "hint", id: "chats-hint" });
  const button = el("button", { type: "button", class: "switch", role: "switch", "aria-checked": "false", "aria-describedby": "chats-hint", click: () => void act("team/chats", { shared: !on }, refresh) },
    el("span", { class: "name" }, "Others can read my chats"), word, el("i", { class: "slide", "aria-hidden": "true" }));
  return {
    element: el("div", { class: "chats-switch" }, button, what, el("a", { class: "go", href: "#/team/me" }, "See what they see")),
    /** @param {import("./types").State} state */
    update({ team, work }) {
      on = team.group?.shares_chats ?? false;
      const open = new Set(team.projects.filter(({ locked }) => !locked).map(({ path }) => path));
      const chats = work.threads.filter(({ project }) => open.has(project)).length;
      button.setAttribute("aria-checked", String(on));
      word.textContent = on ? "On" : "Off";
      what.textContent = on ? `They can read all ${counted(chats, "chat")} in your ${counted(open.size, "open project")}, word for word.` : "They see the name of each piece of work, but not what was said.";
    },
  };
}
