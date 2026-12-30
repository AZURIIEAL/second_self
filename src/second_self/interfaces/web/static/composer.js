/** Where you type. Enter sends, and Shift with Enter starts a new line. */

import { el, icon, say } from "./dom.js";

/** @typedef {import("./types").Mode} Mode */

const MODES = /** @type {const} */ ([["auto", "Auto"], ["ask", "Ask me first"], ["plan", "Only plan"]]);
const ABOUT = { auto: "Claude decides what is safe, and asks about the rest", ask: "Claude asks before every change", plan: "Claude only reads, and says what it would do" };

/** @returns {Mode} */
export function usualMode() {
  const kept = localStorage.getItem("mode");
  return MODES.find(([mode]) => mode === kept)?.[0] ?? "auto";
}

/** @param {Mode} mode @param {(mode: Mode) => void} picked */
export function modePicker(mode, picked) {
  const picker = el("select", { "aria-label": "How much Claude may do without asking", title: ABOUT[mode] },
    ...MODES.map(([value, name]) => el("option", { value, selected: value === mode }, name)));
  picker.addEventListener("change", () => {
    const now = /** @type {Mode} */ (picker.value);
    picker.title = ABOUT[now];
    localStorage.setItem("mode", now);
    picked(now);
  });
  return picker;
}

/** @param {string} hint @param {(text: string) => Promise<unknown>} send @param {string} [draft] */
export function composer(hint, send, draft = "") {
  const field = el("textarea", { rows: 1, placeholder: hint, "aria-label": hint });
  field.value = draft;
  const button = el("button", { type: "submit", class: "send", "aria-label": "Send" }, icon("send"));
  const element = el("form", { class: "composer" }, field, button);
  let sending = false;

  const fit = () => {
    field.style.height = "auto";
    field.style.height = `${Math.min(field.scrollHeight + 2, 280)}px`;
    button.disabled = sending || !field.value.trim();
  };
  field.addEventListener("input", fit);
  field.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" || event.shiftKey || event.isComposing) return;
    event.preventDefault();
    element.requestSubmit();
  });
  element.addEventListener("submit", async (event) => {
    event.preventDefault();
    const text = field.value.trim();
    if (!text || sending) return;
    sending = true;
    field.value = "";
    fit();
    try {
      await send(text);
    } catch (error) {
      field.value = field.value ? `${text}\n${field.value}` : text; // nothing that was typed may get lost
      say(error);
    }
    sending = false;
    fit();
  });
  requestAnimationFrame(fit);
  return { element, focus: () => requestAnimationFrame(() => field.focus()), text: () => field.value };
}
