/** Whose work is on show, and where the pages about it are: your own, or that of somebody in your group. */

/** @typedef {import("./types").ThreadDetail} ThreadDetail */
/** @typedef {import("./types").FoundWork} FoundWork */
/** @typedef {{ mine: boolean, name: string, map: string, chats: string, kept: string }} Whose `kept`: what the browser puts in front of the names under which it remembers this map */
/**
 * Somebody whose work you look at. You can change nothing there.
 * @typedef {object} Friend
 * @property {Whose} whose
 * @property {string} name
 * @property {() => boolean} chats may you read what was said?
 * @property {string} closed what to say if you may not
 * @property {(id: string) => Promise<ThreadDetail>} thread
 * @property {(question: string) => Promise<FoundWork[]>} search
 */

/** @type {Whose} */
export const MINE = { mine: true, name: "", map: "#/now", chats: "#/memories", kept: "" };

/** @param {string} id @param {string} name @returns {Whose} */
export const theirs = (id, name) => ({ mine: false, name, map: `#/team/${id}`, chats: `#/team/${id}/chats`, kept: `${id} ` });
