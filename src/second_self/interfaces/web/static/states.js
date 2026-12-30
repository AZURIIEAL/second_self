/**
 * How an agent is doing, as a name and as a mark. The marks differ in shape, so that nobody
 * has to tell them apart by colour. The open ring always means that an agent is at work.
 */

import { icon, svg } from "./dom.js";

/** @typedef {import("./types").ChatSummary["state"]} AgentState */

export const NAMES = /** @type {const} */ ({ idle: "Your turn", working: "Working", waiting: "Needs you" });
const TURN = 2400; // milliseconds in which the ring goes round

/** @param {AgentState} state */
export function agentMark(state) {
  const inside = {
    idle: () => [svg("circle", { class: "open", cx: 9, cy: 9, r: 6.5 })],
    working: () => [svg("circle", { class: "seat", cx: 9, cy: 9, r: 9 }), ring()],
    waiting: () => [svg("circle", { class: "full", cx: 9, cy: 9, r: 9 }), svg("path", { class: "call", d: "M9 4.6v5.2M9 13.1v.01" })],
  };
  return svg("svg", { viewBox: "0 0 18 18", class: `mark ${state}`, "aria-hidden": "true" }, ...inside[state]());
}

/** Marks are drawn again and again, so the ring starts where the one before it would be now. */
function ring() {
  const drawn = svg("circle", { class: "ring", cx: 9, cy: 9, r: 4.4, pathLength: 100 });
  drawn.style.animationDelay = `-${Date.now() % TURN}ms`;
  return drawn;
}

const ENDS = /** @type {const} */ ({ done: "done", failed: "close", stopped: "stop" });

/** @param {"running" | "done" | "failed" | "stopped"} state */
export function stepMark(state) {
  if (state === "running") return agentMark("working");
  const drawn = icon(ENDS[state]);
  drawn.classList.add("mark", state);
  return drawn;
}
