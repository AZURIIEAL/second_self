/** Talk to the program behind the page. */

const KEY = "key";

/** The key comes with the address when the program opens the page. It is kept here, and not left on show. */
const handed = /^#key=([\w-]+)$/.exec(location.hash)?.[1];
if (handed) {
  localStorage.setItem(KEY, handed);
  history.replaceState(null, "", location.pathname);
}

/** The program answered, and it was a no. */
export class Refused extends Error {
  /** @param {string} message @param {number} status */
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

/** @param {string} what @param {Record<string, string>} [given] @param {AbortSignal} [signal] @returns {Promise<unknown>} */
export async function ask(what, given = {}, signal) {
  const query = new URLSearchParams(given).toString();
  return answer(await fetch(`/api/${what}${query ? `?${query}` : ""}`, { headers: key(), ...(signal && { signal }) }));
}

/** @param {string} what @param {Record<string, string | boolean | Record<string, string>>} given */
export async function change(what, given) {
  const headers = { "Content-Type": "application/json", ...key() };
  return answer(await fetch(`/api/${what}`, { method: "POST", headers, body: JSON.stringify(given) }));
}

const key = () => ({ "X-Second-Self-Key": localStorage.getItem(KEY) ?? "" });

/** @param {Response} response @returns {Promise<unknown>} */
async function answer(response) {
  const found = await response.json();
  if (!response.ok) throw new Refused(found.error ?? "That failed.", response.status);
  return found;
}
