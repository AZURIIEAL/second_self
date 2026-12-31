/** Wheel, fingers and mouse, turned into coming closer and moving over the map. */

/** @typedef {{ x: number, y: number }} Point */
/** @typedef {{ isClose(): boolean, canZoom(): boolean, closer(times: number, at: Point): void, move(x: number, y: number): void }} Hands what can be done with the map */

const NOTCH = { wheel: 0.0022, pinch: 0.011 }; // how much closer one step of a wheel brings you, or of two fingers on a touchpad
const MOST = { wheel: 240, pinch: 40 };
const LINE = 16; // some wheels count in lines
const SLIP = 4; // a click may slip this far before it is a drag
const RESTS = 260; // milliseconds after which the page is no longer being scrolled

let scrolled = -Infinity;
document.addEventListener("scroll", () => (scrolled = performance.now()), { capture: true, passive: true });

/** @param {HTMLElement} stage @param {Hands} hands */
export function gestures(stage, hands) {
  /** @type {Map<number, Point>} */
  const down = new Map();
  let dragged = false;
  const on = (/** @type {{ clientX: number, clientY: number }} */ event) => {
    const box = stage.getBoundingClientRect();
    return { x: event.clientX - box.x, y: event.clientY - box.y };
  };

  stage.addEventListener("wheel", (event) => {
    if (!hands.canZoom()) return;
    const kind = event.ctrlKey ? "pinch" : "wheel"; // a browser reports two fingers on a touchpad like this
    const far = event.deltaY * (event.deltaMode ? LINE : 1);
    // Whoever is scrolling the page past the map, or is already as far away as it goes, means the page.
    if (kind === "wheel" && !hands.isClose() && (far > 0 || performance.now() - scrolled < RESTS)) return;
    event.preventDefault();
    hands.closer(Math.exp(-Math.max(-MOST[kind], Math.min(MOST[kind], far)) * NOTCH[kind]), on(event));
  }, { passive: false });

  stage.addEventListener("pointerdown", (event) => {
    if (event.button === 0 && hands.canZoom() && !(event.target instanceof Element && event.target.closest("button"))) down.set(event.pointerId, on(event));
  });
  stage.addEventListener("pointermove", (event) => {
    const was = down.get(event.pointerId);
    if (!was) return;
    const now = on(event);
    const other = [...down].find(([id]) => id !== event.pointerId)?.[1];
    if (!dragged && !other && (!hands.isClose() || Math.hypot(now.x - was.x, now.y - was.y) < SLIP)) return;
    if (!dragged) {
      dragged = true;
      stage.classList.add("held");
      for (const id of down.keys()) stage.setPointerCapture(id);
    }
    down.set(event.pointerId, now);
    if (other) {
      hands.closer(Math.hypot(now.x - other.x, now.y - other.y) / Math.max(1, Math.hypot(was.x - other.x, was.y - other.y)), { x: (now.x + other.x) / 2, y: (now.y + other.y) / 2 });
      hands.move((now.x - was.x) / 2, (now.y - was.y) / 2);
    } else hands.move(now.x - was.x, now.y - was.y);
  });
  const up = (/** @type {PointerEvent} */ event) => {
    down.delete(event.pointerId);
    if (down.size > 0) return;
    stage.classList.remove("held");
    setTimeout(() => (dragged = false)); // the click that belongs to this comes before that
  };
  stage.addEventListener("pointerup", up);
  stage.addEventListener("pointercancel", up);
  stage.addEventListener("pointerleave", (event) => !dragged && up(event));
  // Letting go after a drag is not a click on what happens to be there.
  stage.addEventListener("click", (event) => dragged && (event.stopPropagation(), event.preventDefault()), { capture: true });
}
