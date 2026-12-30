/** Show what an agent wrote: the parts of Markdown that agents use, as elements and never as HTML. */

import { el } from "./dom.js";

const INLINE = /`([^`]+)`|\*\*(.+?)\*\*|\[([^\]]+)\]\(([^)\s]+)\)/g;

/** @param {string} text @returns {HTMLElement[]} */
export function markdown(text) {
  const lines = text.replaceAll("\r", "").split("\n");
  /** @type {HTMLElement[]} */
  const blocks = [];
  let at = 0;
  /** Take lines for as long as they fit. @param {(line: string) => boolean} fits */
  const take = (fits) => {
    const from = at;
    while (at < lines.length && fits(lines[at] ?? "")) at++;
    return lines.slice(from, at);
  };
  while (at < lines.length) {
    const line = lines[at] ?? "";
    if (line.trim() === "") {
      at++;
    } else if (isFence(line)) {
      at++;
      const code = take((next) => !isFence(next));
      at++;
      blocks.push(el("pre", {}, el("code", {}, code.join("\n"))));
    } else if (/^#{1,6} /.test(line)) {
      at++;
      blocks.push(el("h4", {}, ...inline(line.replace(/^#+ /, ""))));
    } else if (isRow(line)) {
      blocks.push(table(take(isRow)));
    } else if (isItem(line)) {
      const items = take((next) => isItem(next) || /^\s+\S/.test(next));
      blocks.push(list(items));
    } else {
      const words = take((next) => next.trim() !== "" && !isFence(next) && !isRow(next) && !isItem(next) && !/^#{1,6} /.test(next));
      blocks.push(el("p", {}, ...inline(words.join("\n"))));
    }
  }
  return blocks;
}

/** @param {string} line */
const isFence = (line) => line.trimStart().startsWith("```");
/** @param {string} line */
const isRow = (line) => line.trimStart().startsWith("|");
/** @param {string} line */
const isItem = (line) => /^\s*([-*]|\d+\.) /.test(line);

/** @param {string[]} lines */
function list(lines) {
  /** @type {string[]} */
  const items = [];
  for (const line of lines) {
    if (isItem(line)) items.push(line.replace(/^\s*([-*]|\d+\.) /, ""));
    else items[items.length - 1] += `\n${line.trim()}`;
  }
  return el(/^\s*\d/.test(lines[0] ?? "") ? "ol" : "ul", {}, ...items.map((item) => el("li", {}, ...inline(item))));
}

/** @param {string[]} lines */
function table(lines) {
  const rows = lines.map((line) => line.trim().replace(/^\||\|$/g, "").split("|").map((cell) => cell.trim()));
  const body = rows.filter((row) => !row.every((cell) => /^:?-+:?$/.test(cell)));
  const [head, ...rest] = body;
  const row = (/** @type {string[]} */ cells, /** @type {"th" | "td"} */ tag) =>
    el("tr", {}, ...cells.map((cell) => el(tag, {}, ...inline(cell))));
  return el("div", { class: "wide" }, el("table", {}, el("thead", {}, row(head ?? [], "th")), el("tbody", {}, ...rest.map((cells) => row(cells, "td")))));
}

/** @param {string} text @returns {(Node | string)[]} */
function inline(text) {
  /** @type {(Node | string)[]} */
  const parts = [];
  let from = 0;
  for (const found of text.matchAll(INLINE)) {
    const [whole, code, strong, label, target] = found;
    parts.push(text.slice(from, found.index));
    if (code !== undefined) parts.push(el("code", {}, code));
    else if (strong !== undefined) parts.push(el("strong", {}, ...inline(strong)));
    else if (target !== undefined && /^https?:\/\//.test(target)) parts.push(el("a", { href: target, target: "_blank", rel: "noopener noreferrer" }, label ?? target));
    else parts.push(label ?? "");
    from = found.index + whole.length;
  }
  parts.push(text.slice(from));
  return parts;
}
