/** What Team shows while you work alone: start a group, or join the one of somebody else. */

import { el } from "./dom.js";
import { act } from "./questions.js";

/** @param {() => Promise<void>} refresh @param {HTMLElement} projects what others will be able to ask about */
export function joiningView(refresh, projects) {
  const me = field("What the others will call you", 40);
  const name = field("Such as Studio Two", 40, "Name of the group");
  const code = field("The code you were given", 80, "Code");
  const element = el("div", { class: "first" },
    el("header", {}, el("h1", {}, "Work with others"),
      el("p", { class: "lead" }, "Their agents can ask yours about your work, and yours can ask theirs. Your agent looks in your memory and in your committed code, and answers without you.")),
    el("label", { class: "me" }, el("span", {}, "Your name"), me),
    el("div", { class: "ways" },
      way("Start a group", "Then invite the others with a code.", name, "Start", "Starting", () => act("team/start", { name: name.value.trim(), me: me.value.trim() }, refresh)),
      way("Join with a code", "You get it from somebody who is in the group already.", code, "Join", "Joining", () => act("team/join", { code: code.value.trim(), me: me.value.trim() }, refresh))),
    projects);
  return {
    element,
    /** @param {string} suggested */
    update(suggested) {
      if (!me.value && document.activeElement !== me) me.value = suggested;
    },
  };
}

/** @param {string} placeholder @param {number} longest @param {string} [label] */
const field = (placeholder, longest, label) => el("input", { type: "text", placeholder, "aria-label": label, maxlength: longest, autocomplete: "off", spellcheck: "false" });

/** @param {string} title @param {string} about @param {HTMLInputElement} field @param {string} name @param {string} busy @param {() => Promise<boolean>} go */
function way(title, about, field, name, busy, go) {
  const button = el("button", { type: "submit" }, name);
  const form = el("form", {}, el("h2", {}, title), el("p", { class: "hint" }, about), el("div", { class: "instead" }, field, button));
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!field.value.trim()) return field.focus();
    [button.disabled, button.textContent] = [true, `${busy}…`]; // the other computer may take a moment
    void go().finally(() => ([button.disabled, button.textContent] = [false, name]));
  });
  return form;
}
