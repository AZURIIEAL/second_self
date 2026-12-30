/** May your group ask about a project? They may, unless you lock it. The same lock is on the map and under Team. */

import { el, icon, projectName, say } from "./dom.js";
import { change } from "./server.js";

/** @param {string} project its whole path @param {boolean} locked */
export function lockWords(project, locked) {
  const name = projectName(project);
  return locked ? `Nobody can ask about ${name}. Click to unlock.` : `Your group can ask about ${name}. Click to lock.`;
}

/** @param {string} project @param {boolean} locked @param {() => Promise<void>} refresh */
export async function setLock(project, locked, refresh) {
  try {
    await change("lock", { project, locked });
    await refresh();
    const name = projectName(project);
    say(locked ? `${name} is locked. Nobody can ask about it.` : `${name} is open to your group.`);
  } catch (error) {
    say(error);
  }
}

/** @param {import("./types").SharedProject} project @param {() => Promise<void>} refresh */
export function lockButton({ path, name, locked }, refresh) {
  return el("button", { type: "button", class: locked ? "lock shut" : "lock", "aria-pressed": String(locked), title: `${lockWords(path, locked)}\n${path}`, click: () => void setLock(path, !locked, refresh) },
    icon(locked ? "lock" : "unlock"), el("span", { class: "name" }, name), el("span", { class: "how" }, locked ? "Only you" : "Open"));
}
