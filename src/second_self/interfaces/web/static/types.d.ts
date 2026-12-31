/** What the server sends. Each has the same name and fields as the DTO in Python. */

export interface ThreadSummary {
  id: string;
  name: string;
  project: string;
  layer: "active" | "recent" | "archive";
  warmth: number;
  messages: number;
  last_at: number;
  quiet_for: number;
  pinned: boolean;
  unfinished: boolean;
}

export interface Decision {
  question: string;
  picked: string;
  turned_down: string[];
}

export interface Exchange {
  id: string;
  session: string;
  at: number;
  asked: string;
  outcome: string;
  changed: string[];
  decisions: Decision[];
  is_work: boolean;
}

export interface ThreadDetail {
  thread: ThreadSummary;
  exchanges: Exchange[];
}

export interface AgentAtWork {
  session: string;
  project: string;
  working: boolean;
  since: number;
  doing: string;
  helpers: string[];
  asked: string;
  thread: string | null;
  thread_name: string;
}

export interface OpenEnd {
  kind: "question" | "changes" | "tests";
  project: string;
  at: number;
  questions: string[];
  about: string;
  files: string[];
  by_hand: string[];
  thread: string | null;
  message: string | null;
}

export interface OwnCommit {
  project: string;
  at: number;
  subject: string;
}

export interface SessionSummary {
  id: string;
  name: string;
  project: string;
  last_at: number;
  messages: number;
}

export type Mode = "auto" | "ask" | "plan";

export interface ChatSummary {
  id: string;
  name: string;
  folder: string;
  mode: Mode;
  state: "idle" | "working" | "waiting";
  session: string | null;
  last_at: number;
}

export interface ChatQuestion {
  text: string;
  options: { label: string; about: string }[];
  several: boolean;
  picked: string;
}

export interface ChatEntry {
  number: number;
  kind: "said" | "answer" | "step" | "request" | "note";
  text: string;
  title: string;
  detail: string;
  lines: string[];
  added: number;
  removed: number;
  output: string;
  state: "" | "running" | "done" | "failed" | "stopped" | "open" | "allowed" | "refused" | "withdrawn";
  request: string;
  questions: ChatQuestion[];
  can_remember: boolean;
}

export interface ChatNews {
  chat: ChatSummary;
  version: number;
  entries: ChatEntry[];
}

export interface FoundWork {
  work: { id: string; name: string; project: string; layer: ThreadSummary["layer"]; last_at: number; messages: number };
  excerpts: { id: string; at: number; asked: string; outcome: string; decided: string[] }[];
  covers: number;
}

export interface KnownTrait {
  id: string;
  statement: string;
  standing: "earned" | "noticed";
  confirmed: boolean;
  occasions: number;
  evidence: { at: number; quote: string }[];
}

/** Somebody in the group. */
export interface Person {
  id: string;
  name: string;
  computer: string;
  online: boolean;
  seen_at: number;
  let_in: boolean;
  invited_by: string;
  projects: string[];
  rule: "itself" | "ask" | "off";
  asked: number;
  /** What of yours they look at, at this moment. */
  looking: "" | "map" | "chat";
}

/** Work of somebody else, as they show it. */
export type ShownWork = Omit<ThreadSummary, "warmth" | "pinned">;

export interface ShownAgent extends Pick<AgentAtWork, "project" | "working" | "since" | "asked" | "doing" | "helpers"> {
  work: string | null;
  work_name: string;
}

export interface ShownChat {
  work: ShownWork;
  messages: Omit<Exchange, "session" | "is_work">[];
}

/** What somebody shows of their work. The map is left out while it is still the one with the same mark. */
export interface Sight {
  chats: boolean;
  agents: ShownAgent[];
  map: { mark: string; works: ShownWork[]; ties: WorkTie[]; files: { path: string; works: string[] }[] } | null;
}

/** A question between two agents, or something else that happened. */
export interface LogLine {
  id: string;
  at: number;
  kind: string;
  direction: "in" | "out" | "";
  person: string;
  project: string;
  branch: string;
  question: string;
  state: "working" | "answered" | "unsure" | "prepared" | "waiting" | "refused" | "stopped" | "failed" | "";
  doing: string;
  looked: string[];
  answer: string;
  why: string;
  seconds: number;
  tokens: number;
  held: number;
  thread: string | null;
  by_hand: boolean;
  correction: string;
  detail: string;
}

export interface LogPage {
  lines: LogLine[];
  more: boolean;
}

/** A project that others could ask about, unless it is locked. */
export interface SharedProject {
  path: string;
  name: string;
  locked: boolean;
}

export interface Team {
  group: { name: string; me: string; port: number; rule: Person["rule"]; a_day: number; longest: number; shares_chats: boolean } | null;
  people: Person[];
  invitation: { code: string; until: number; address: string } | null;
  projects: SharedProject[];
  busy: LogLine[];
  waiting: number;
  suggested_name: string;
  problem: string;
}

export interface Work {
  current: string | null;
  threads: ThreadSummary[];
}

/** Two pieces of work that used the same files. The rarer the file, the stronger the tie. */
export interface WorkTie {
  one: string;
  other: string;
  strength: number;
  files: string[];
}

/** A file, and every piece of work that read or changed it. */
export interface SharedFile {
  path: string;
  threads: string[];
}

export interface TiedWork {
  ties: WorkTie[];
  files: SharedFile[];
}

/** Everything the page knows at this moment. */
export interface State {
  work: Work;
  tied: TiedWork;
  sessions: SessionSummary[];
  agents: AgentAtWork[];
  chats: ChatSummary[];
  open: { ends: OpenEnd[]; own_commits: OwnCommit[] };
  team: Team;
}

/** One page of the app. `update` runs whenever something changed. */
export interface View {
  element: HTMLElement;
  update(state: State): void;
  /** Show another part of the same page, and keep what was typed. */
  go?(id: string | null, project: string, file: string): void;
  /** Another page is shown instead. */
  leave?(): void;
}
