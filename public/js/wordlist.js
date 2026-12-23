// Loads words.txt and turns it into something the search code can use.
// The file format is explained in docs/01-word-list.md.

/**
 * @typedef {object} Entry
 * @property {string} word    How to show the word, e.g. "café" or "Paris"
 * @property {string} letters What goes in the grid, e.g. "cafe" or "paris"
 * @property {number} level   How common it is: 10 (everyday) to 80 (obscure)
 */

/**
 * Reduce a word to the plain letters a-z that you would write in a crossword.
 * @param {string} word
 * @returns {string}
 */
export function lettersOf(word) {
  return word
    .normalize('NFD') // split "é" into "e" plus a separate accent mark
    .replace(/ø/gi, 'o') // ø is a letter of its own, so NFD leaves it alone
    .toLowerCase()
    .replace(/[^a-z]/g, ''); // drop accent marks, apostrophes and spaces
}

/**
 * @param {string} text The contents of words.txt
 * @returns {Entry[]} Most common words first
 */
export function parseWordList(text) {
  const entries = [];
  let level = 0;
  for (const line of text.split('\n')) {
    if (line === '') continue;
    if (line.startsWith('#')) {
      level = Number(line.slice(1));
    } else {
      entries.push({ word: line, letters: lettersOf(line), level });
    }
  }
  return entries;
}

/**
 * Download and parse the word list. Runs in the browser.
 * @param {string | URL} [url]
 * @returns {Promise<Entry[]>}
 */
export async function loadWordList(url = new URL('../words.txt', import.meta.url)) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Could not load the word list (HTTP ${response.status})`);
  }
  return parseWordList(await response.text());
}
