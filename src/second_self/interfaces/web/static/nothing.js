/** What the page knows before anything was read. */

/** @type {import("./types").State} */
export const NOTHING = {
  work: { current: null, threads: [] }, tied: { ties: [], files: [] }, sessions: [], agents: [], chats: [], open: { ends: [], own_commits: [] },
  team: { group: null, people: [], invitation: null, projects: [], busy: [], waiting: 0, suggested_name: "", problem: "" },
};
