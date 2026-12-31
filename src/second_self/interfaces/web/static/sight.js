/** Read what somebody in your group shows of their work, and put it into the words the page has for your own. */

import { NOTHING } from "./nothing.js";
import { ask } from "./server.js";

/** @typedef {import("./types").State} State */
/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").ThreadDetail} ThreadDetail */
/** @typedef {import("./types").FoundWork} FoundWork */
/** @typedef {import("./types").Sight} Sight */
/** @typedef {import("./types").ShownWork} ShownWork */
/** @typedef {import("./types").ShownAgent} ShownAgent */
/** @typedef {import("./types").ShownChat} ShownChat */

export class Looking {
  /** @param {string} person their id, or "me" for what the others see of you */
  constructor(person) {
    this.person = person;
    this.mark = "";
    this.chats = false;
    /** Stays the same object for as long as nothing changed, so that nothing is drawn again. @type {State} */
    this.state = NOTHING;
    this.agents = "";
  }

  /** @param {boolean} reading is a chat open? @returns {Promise<boolean>} whether something changed */
  async look(reading) {
    const sight = /** @type {Sight} */ (await ask("team/look", { person: this.person, known: this.mark, ...(reading && { reading: "yes" }) }));
    const agents = JSON.stringify(sight.agents);
    const changed = sight.map !== null || agents !== this.agents || sight.chats !== this.chats;
    if (sight.map) {
      const { mark, works, ties, files } = sight.map;
      this.mark = mark;
      this.state = { ...this.state, work: { current: null, threads: works.map(thread) }, tied: { ties, files: files.map(({ path, works }) => ({ path, threads: works })) } };
    }
    if (agents !== this.agents) this.state = { ...this.state, agents: sight.agents.map(agent) };
    [this.agents, this.chats] = [agents, sight.chats];
    return changed;
  }

  /** @param {string} id @returns {Promise<ThreadDetail>} */
  async thread(id) {
    const { work, messages } = /** @type {ShownChat} */ (await ask("team/chat", { person: this.person, work: id }));
    return { thread: thread(work), exchanges: messages.map((said) => ({ ...said, session: "", is_work: true })) };
  }

  /** @param {string} words @returns {Promise<FoundWork[]>} */
  async search(words) {
    const { works } = /** @type {{ works: string[] }} */ (await ask("team/search", { person: this.person, words }));
    const known = new Map(this.state.work.threads.map((thread) => [thread.id, thread]));
    return works.flatMap((id) => known.get(id) ?? []).map((work) => ({ work, excerpts: [], covers: 1 }));
  }
}

/** How warm it is exactly is not told, so what stands for it is the least it has to be for its layer. */
const WARMTH = { active: 0.25, recent: 0.03, archive: 0 };

/** @param {ShownWork} work @returns {ThreadSummary} */
const thread = (work) => ({ ...work, warmth: WARMTH[work.layer], pinned: false });

/** @param {ShownAgent} agent @returns {State["agents"][number]} */
const agent = ({ work, work_name, ...rest }) => ({ ...rest, session: "", thread: work, thread_name: work_name });
