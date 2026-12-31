/**
 * Which lines to show while you see all of it. There can be hundreds, and then none of them says anything.
 * These say what hangs together: the strongest line of everything, and one between two projects.
 */

/** @typedef {import("./types").ThreadSummary} ThreadSummary */
/** @typedef {import("./types").WorkTie} WorkTie */

/** @param {WorkTie[]} ties @param {Map<string, ThreadSummary>} threads @returns {Set<WorkTie>} */
export function backbone(ties, threads) {
  /** @type {Map<string, string>} */
  const next = new Map(); // from each piece of work to another one of its group
  const group = (/** @type {string} */ id) => {
    let last = id;
    for (let one = next.get(last); one !== undefined; one = next.get(last)) last = one;
    return last;
  };
  /** @type {Set<string>} */
  const pairs = new Set();
  return new Set([...ties].sort((a, b) => b.strength - a.strength).filter(({ one, other }) => {
    const projects = [one, other].map((id) => threads.get(id)?.project ?? "").sort();
    if (projects[0] !== projects[1]) return !pairs.has(projects.join("\n")) && pairs.add(projects.join("\n"));
    const [a, b] = [group(one), group(other)];
    if (a !== b) next.set(a, b);
    return a !== b;
  }));
}
