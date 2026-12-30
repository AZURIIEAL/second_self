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
  chat: "M4 5h16v11H11l-4.5 4v-4H4Z",
  add: "M12 5v14M5 12h14",
  stop: "M7 7h10v10H7Z",
  close: "M6 6l12 12M18 6 6 18",
  send: "M12 19V5M6 11l6-6 6 6",
  now: "M12 12h.01M12 7a5 5 0 1 0 5 5M12 2.5A9.5 9.5 0 1 0 21.5 12",
  memories: "M4 6h16M4 12h16M4 18h10",
  you: "M12 11.5a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM4.5 20.5a7.5 7.5 0 0 1 15 0",
  search: "M10.5 17a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13ZM20 20l-4.8-4.8",
  theme: "M12 3a9 9 0 1 0 0 18ZM12 3a9 9 0 0 1 0 18",
  pin: "M9 4h6l-1 6 3 3H7l3-3-1-6ZM12 13v7",
  done: "M5 12.5l4.5 4.5L19 7.5",
  rename: "M4 20l1-4.5L16 4.5l3.5 3.5L8.5 19 4 20ZM13.5 7l3.5 3.5",
  back: "M14.5 5.5 8 12l6.5 6.5",
};

/** @param {keyof typeof DRAWINGS} name */
export function icon(name) {
  return svg("svg", { viewBox: "0 0 24 24", class: "icon", "aria-hidden": "true" }, svg("path", { d: DRAWINGS[name] }));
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
  const form = el("form", { class: "rename" }, field, el("button", { type: "submit" }, "Save"));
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
