/** Look up what belongs together: which work used the same files. */

/** @typedef {import("./types").TiedWork} TiedWork */
/** @typedef {import("./types").WorkTie} WorkTie */
/** @typedef {import("./types").SharedFile} SharedFile */
/** @typedef {{ id: string, tie: WorkTie }} Neighbour */

export class Ties {
  /** @param {TiedWork} tied */
  constructor({ ties, files }) {
    this.all = ties;
    this.files = files;
    /** @type {Map<string, Neighbour[]>} */
    this.neighbours = new Map();
    for (const tie of ties) {
      this.neighbours.set(tie.one, [...(this.neighbours.get(tie.one) ?? []), { id: tie.other, tie }]);
      this.neighbours.set(tie.other, [...(this.neighbours.get(tie.other) ?? []), { id: tie.one, tie }]);
    }
    for (const list of this.neighbours.values()) list.sort((a, b) => b.tie.strength - a.tie.strength);
    this.users = new Map(files.map((file) => [file.path, file.threads]));
  }

  /** What belongs to this work, the closest first. @param {string} id @returns {Neighbour[]} */
  of(id) {
    return this.neighbours.get(id) ?? [];
  }
}

/** The file in the most pieces of work first. @param {SharedFile} a @param {SharedFile} b */
export const mostUsed = (a, b) => b.threads.length - a.threads.length || a.path.localeCompare(b.path);

/** Where the map stands in front of a file. @param {string} path @param {import("./whose.js").Whose} whose */
export const fileAddress = (path, whose) => `${whose.map}?file=${encodeURIComponent(path)}`;

/** The end of a path is enough to know a file by. @param {string} path */
export function fileName(path) {
  return path.split("/").slice(-2).join("/");
}
