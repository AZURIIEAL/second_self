/** How hot a piece of work looks. The program works out how likely you are to come back to it, and this makes a colour of that. */

/** @typedef {import("./types").ThreadSummary} ThreadSummary */

const HOT = 0.25; // from this chance on the program calls it active, and it is as orange as it gets
const LEFT = 0.03; // under this chance it is in the archive
const COLD = 0.0002; // and here nothing is left of the heat
const PALES = 1.35; // makes what cools down look different from what is hot
const WARM = 0.45; // the heat that has the colour between orange and grey

/**
 * From 0 for cold to 1 for hot. Chances fall by half again and again, so what counts is how often they did: without that,
 * all of the archive would look the same.
 * @param {Pick<ThreadSummary, "warmth" | "layer">} work
 */
export function heatOf({ warmth, layer }) {
  const chance = layer === "archive" ? Math.min(warmth, LEFT) : warmth; // you can say that something is finished while it is still hot
  return Math.min(1, Math.max(0, Math.log(chance / COLD) / Math.log(HOT / COLD))) ** PALES;
}

/** What a heat is mixed of, in percent: from grey to warm first, and from there to hot. @param {number} heat */
export function colourOf(heat) {
  const percent = (/** @type {number} */ share) => Math.round(100 * Math.min(1, Math.max(0, share)));
  return { hot: percent((heat - WARM) / (1 - WARM)), warm: percent(heat / WARM) };
}
