/** Talk to the program behind the page. */

/** @param {string} what @param {Record<string, string>} [given] @returns {Promise<unknown>} */
export async function ask(what, given = {}) {
  const query = new URLSearchParams(given).toString();
  return answer(await fetch(`/api/${what}${query ? `?${query}` : ""}`));
}

/** @param {string} what @param {Record<string, string | boolean>} given */
export async function change(what, given) {
  const headers = { "Content-Type": "application/json" };
  return answer(await fetch(`/api/${what}`, { method: "POST", headers, body: JSON.stringify(given) }));
}

/** @param {Response} response @returns {Promise<unknown>} */
async function answer(response) {
  const found = await response.json();
  if (!response.ok) throw new Error(found.error ?? "That failed.");
  return found;
}
