// Builds public/words.txt from the SCOWL word lists.
//
//   node tools/build-wordlist.js path/to/scowl-2020.12.07
//
// docs/01-word-list.md explains where to get SCOWL and why these choices were made.

import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';
import { lettersOf } from '../public/js/wordlist.js';

// For each kind of SCOWL file, the most obscure level we accept.
// Kinds that are not listed here (abbreviations, hacker slang, Roman numerals) are left out.
const MAX_LEVEL = {
  words: 80,
  upper: 80, // capitalised words found in dictionaries: Paris, Easter
  contractions: 80, // o'clock, ma'am
  'proper-names': 70, // level 80 is mostly surnames and small US towns
};

// "variant_3" holds spellings SCOWL describes as seldom used and perhaps incorrect.
const SKIPPED_SPELLINGS = new Set(['variant_3', 'special']);

const SINGLE_LETTER_WORDS = new Set(['a', 'i', 'o']);

/** Split a name such as "british-words.35" into its parts. */
function parseFileName(name) {
  const match = name.match(/^([a-z_0-9]+)-([a-z-]+)\.(\d+)$/);
  return match && { spelling: match[1], kind: match[2], level: Number(match[3]) };
}

/** Should `a` replace `b` when both have the same letters, like "polish" and "Polish"? */
function isBetter(a, b) {
  if (a.level !== b.level) return a.level < b.level; // more common first
  const capitals = (word) => (word === word.toLowerCase() ? 0 : 1);
  if (capitals(a.word) !== capitals(b.word)) return capitals(a.word) < capitals(b.word);
  const extras = (word) => word.replace(/[A-Za-z]/g, '').length; // accents, apostrophes
  if (extras(a.word) !== extras(b.word)) return extras(a.word) < extras(b.word);
  return a.word < b.word; // so that every build gives the same answer
}

function collectWords(finalDir) {
  const best = new Map(); // letters -> { word, letters, level }
  for (const name of readdirSync(finalDir)) {
    const file = parseFileName(name);
    if (!file || SKIPPED_SPELLINGS.has(file.spelling)) continue;
    if (!(file.level <= MAX_LEVEL[file.kind])) continue; // also skips unlisted kinds

    // SCOWL files are in the older ISO-8859-1 encoding, not UTF-8.
    for (const word of readFileSync(join(finalDir, name), 'latin1').split('\n')) {
      if (word === '' || word.endsWith("'s")) continue; // skip possessives: "dog's"
      const letters = lettersOf(word);
      if (letters.length === 1 && !SINGLE_LETTER_WORDS.has(letters)) continue;
      const entry = { word, letters, level: file.level };
      if (!best.has(letters) || isBetter(entry, best.get(letters))) best.set(letters, entry);
    }
  }
  return [...best.values()];
}

/** Write a "#level" heading, then that level's words in alphabetical order. */
function format(entries) {
  const levels = [...new Set(entries.map((entry) => entry.level))].sort((a, b) => a - b);
  const lines = [];
  for (const level of levels) {
    const group = entries.filter((entry) => entry.level === level);
    group.sort((a, b) => (a.letters < b.letters ? -1 : 1));
    lines.push(`#${level}`);
    for (const entry of group) lines.push(entry.word);
    console.log(`level ${level}: ${group.length.toLocaleString('en-GB')} words`);
  }
  return lines.join('\n') + '\n';
}

const scowlDir = process.argv[2];
if (!scowlDir) {
  console.error('Usage: node tools/build-wordlist.js path/to/scowl-2020.12.07');
  process.exit(1);
}

const entries = collectWords(join(scowlDir, 'final'));
const text = format(entries);
const output = fileURLToPath(new URL('../public/words.txt', import.meta.url));
writeFileSync(output, text);

const kb = (bytes) => `${Math.round(bytes / 1000).toLocaleString('en-GB')} KB`;
console.log(`total: ${entries.length.toLocaleString('en-GB')} words`);
console.log(`size: ${kb(Buffer.byteLength(text))}, or ${kb(gzipSync(text).length)} gzipped`);
