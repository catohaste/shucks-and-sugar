import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { lettersOf, parseWordList } from '../public/js/wordlist.js';

const entries = parseWordList(readFileSync(new URL('../public/words.txt', import.meta.url), 'utf8'));
const byLetters = new Map(entries.map((entry) => [entry.letters, entry]));

test('lettersOf keeps only the letters written in the grid', () => {
  assert.equal(lettersOf('café'), 'cafe');
  assert.equal(lettersOf("o'clock"), 'oclock');
  assert.equal(lettersOf('Paris'), 'paris');
  assert.equal(lettersOf('smørrebrød'), 'smorrebrod');
});

test('parseWordList gives each word the level of the heading above it', () => {
  assert.deepEqual(parseWordList('#10\ncat\n#50\nParis\n'), [
    { word: 'cat', letters: 'cat', level: 10 },
    { word: 'Paris', letters: 'paris', level: 50 },
  ]);
});

test('British and American spellings are both present', () => {
  for (const word of ['colour', 'color', 'realise', 'realize']) assert.ok(byLetters.has(word), word);
});

test('names, contractions and accented words keep their display form', () => {
  assert.equal(byLetters.get('paris').word, 'Paris');
  assert.equal(byLetters.get('oclock').word, "o'clock");
  assert.equal(byLetters.get('cafe').word, 'café');
});

test('possessives, stray letters and very obscure words are left out', () => {
  assert.ok(!entries.some((entry) => entry.word.endsWith("'s")));
  const single = entries.filter((entry) => entry.letters.length === 1);
  assert.deepEqual(single.map((entry) => entry.letters).sort(), ['a', 'i', 'o']);
  assert.ok(!byLetters.has('thrangity'));
});

test('every entry is unique, and common words come first', () => {
  assert.equal(byLetters.size, entries.length);
  assert.ok(entries.every((entry, i) => i === 0 || entries[i - 1].level <= entry.level));
});
