/**
 * Build the page out of elements. Text always goes in as text and never as HTML, because
 * past conversations can contain anything.
 */

/** @typedef {Node | string | false | null | undefined} Child */
/** @typedef {Record<string, string | number | boolean | ((event: Event) => void) | undefined>} Properties */

const SVG = "http://www.w3.org/2000/svg";

/**
 * @template {keyof HTMLElementTagNameMap} Tag
 * @param {Tag} tag @param {Properties} [properties] @param {...Child} children
 * @returns {HTMLElementTagNameMap[Tag]}
 */
export function el(tag, properties = {}, ...children) {
  return fill(document.createElement(tag), properties, children);
}

/**
 * Put new parts in, unless they would look the same. What has the focus keeps it.
 * @param {HTMLElement} box @param {...Child} parts
 */
export function renew(box, ...parts) {
  const next = el("div", {}, ...parts);
  const same = next.childNodes.length === box.childNodes.length && [...next.childNodes].every((part, n) => part.isEqualNode(box.childNodes[n] ?? null));
  if (same) return;
  const focused = box.contains(document.activeElement) ? document.activeElement?.getAttribute("href") : null;
  box.replaceChildren(...next.childNodes);
  if (focused) /** @type {HTMLElement | null} */ (box.querySelector(`[href="${CSS.escape(focused)}"]`))?.focus();
}

/**
 * @template {keyof SVGElementTagNameMap} Tag
 * @param {Tag} tag @param {Properties} [properties] @param {...Child} children
 * @returns {SVGElementTagNameMap[Tag]}
 */
export function svg(tag, properties = {}, ...children) {
  return fill(document.createElementNS(SVG, tag), properties, children);
}

/** @template {Element} Made @param {Made} element @param {Properties} properties @param {Child[]} children */
function fill(element, properties, children) {
  for (const [name, value] of Object.entries(properties)) {
    if (typeof value === "function") element.addEventListener(name, value);
    else if (value === true) element.setAttribute(name, "");
    else if (value !== false && value !== undefined) element.setAttribute(name, String(value));
  }
  element.append(...children.filter((child) => child !== false && child !== null && child !== undefined));
  return element;
}

const DRAWINGS = {
  chat: "M4 5.5h16v11h-8.5L7 20.5v-4H4Z",
  now: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18ZM12 7.5V12l3 2",
  memories: "M12 3.5 3.5 8l8.5 4.5L20.5 8ZM3.5 12l8.5 4.5 8.5-4.5M3.5 16l8.5 4.5 8.5-4.5",
  you: "M12 11.5a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM4.5 20.5a7.5 7.5 0 0 1 15 0Z",
  search: "M10.5 17a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13ZM20 20l-4.8-4.8",
  theme: "M12 3a9 9 0 1 0 0 18ZM12 3a9 9 0 0 1 0 18",
  look: "M2.5 12S6 5.8 12 5.8 21.5 12 21.5 12 18 18.2 12 18.2 2.5 12 2.5 12ZM12 9.2a2.8 2.8 0 1 0 0 5.6 2.8 2.8 0 0 0 0-5.6Z",
  unlock: "M6 11h12v9H6ZM8.5 11V7.4a3.5 3.5 0 0 1 6.7-1.4",
  team: "M9 11.2a3.4 3.4 0 1 0 0-6.8 3.4 3.4 0 0 0 0 6.8ZM2.8 19.5a6.2 6.2 0 0 1 12.4 0ZM15.6 11a3.1 3.1 0 1 0-.9-6M17.4 13.9a5.4 5.4 0 0 1 3.9 5.6h-3",
  lock: "M6 11h12v9H6ZM8.5 11V8a3.5 3.5 0 0 1 7 0v3",
  pin: "M9 4h6l-1 6 3 3H7l3-3-1-6ZM12 13v7",
  done: "M5 12.5l4.5 4.5L19 7.5",
  stop: "M7 7h10v10H7Z",
  close: "M6.5 6.5l11 11M17.5 6.5l-11 11",
  send: "M12 19V5M6 11l6-6 6 6",
  rename: "M4 20l1-4.5L16 4.5l3.5 3.5L8.5 19 4 20ZM13.5 7l3.5 3.5",
  back: "M14.5 5.5 8 12l6.5 6.5",
  arrow: "M4.5 12h15M13.5 6l6 6-6 6",
  unfold: "M9 6l6 6-6 6",
  plus: "M12 5.5v13M5.5 12h13",
  minus: "M5.5 12h13",
  whole: "M4.5 9V4.5H9M15 4.5h4.5V9M19.5 15v4.5H15M9 19.5H4.5V15",
  ring: "M12 5.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13Z",
  question: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18ZM9.5 9.6a2.5 2.5 0 1 1 3.6 2.3c-.8.4-1.1.8-1.1 1.7M12 16.6v.01",
  changes: "M6 3.5h8l4.5 4.5v12.5H6ZM12 9v5M9.5 11.5h5M9.5 17h5",
  tests: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18ZM9 9l6 6M15 9l-6 6",
};

/** @param {keyof typeof DRAWINGS} name */
export function icon(name) {
  return svg("svg", { viewBox: "0 0 24 24", class: `icon i-${name}`, "aria-hidden": "true" }, svg("path", { d: DRAWINGS[name] }));
}

/** The name of the folder, which is what a project is called. @param {string} path */
export function projectName(path) {
  return path.split(/[\\/]/).filter(Boolean).at(-1) ?? path;
}

/** @param {number} seconds since 1970 */
export function ago(seconds) {
  const minutes = Math.max(0, (Date.now() / 1000 - seconds) / 60);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${Math.floor(minutes)} min ago`;
  if (minutes < 60 * 24) return `${Math.floor(minutes / 60)} h ago`;
  return day(seconds);
}

/** How long something has been going on. @param {number} seconds since 1970 */
export function duration(seconds) {
  const minutes = Math.max(0, Math.floor((Date.now() / 1000 - seconds) / 60));
  if (minutes < 1) return "less than a minute";
  if (minutes < 60) return `${minutes} min`;
  if (minutes < 60 * 24) return `${Math.floor(minutes / 60)} h ${minutes % 60} min`;
  return counted(Math.floor(minutes / (60 * 24)), "day");
}

/** @param {number} seconds since 1970 */
export function day(seconds) {
  const at = new Date(seconds * 1000);
  const year = at.getFullYear() === new Date().getFullYear() ? undefined : "numeric";
  return at.toLocaleDateString("en-GB", { day: "numeric", month: "short", year });
}

/** @param {number} seconds since 1970 */
export function clock(seconds) {
  return `${day(seconds)}, ${new Date(seconds * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}`;
}

/** @param {number} count @param {string} one */
export function counted(count, one) {
  return `${count} ${one}${count === 1 ? "" : "s"}`;
}

/**
 * Let a line of text be changed where it stands. Escape leaves it as it was.
 * @param {HTMLElement} line @param {string} label @param {(text: string) => void} save
 */
export function editInPlace(line, label, save) {
  const field = el("input", { value: line.textContent ?? "", "aria-label": label, maxlength: 300 });
  const form = el("form", { class: "rename" }, field, el("button", { type: "submit", class: "main" }, "Save"));
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = field.value.trim();
    form.replaceWith(line);
    if (!text || text === line.textContent) return;
    line.textContent = text;
    save(text);
  });
  form.addEventListener("keydown", (event) => event.key === "Escape" && form.replaceWith(line));
  line.replaceWith(form);
  field.select();
}

/** Say something for a moment, such as what went wrong. @param {unknown} what */
export function say(what) {
  const note = el("div", { class: "note", role: "status" }, what instanceof Error ? what.message : String(what));
  document.body.append(note);
  setTimeout(() => note.remove(), 5000);
}
