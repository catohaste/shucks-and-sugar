"""The searches themselves. Nothing in this file knows about the web.

How it works is explained in docs/02-search-api.md.
"""

import re
from collections import defaultdict
from collections.abc import Iterable

from api.wordlist import Entry, remove_accents


class InvalidQuery(ValueError):
    """The search text cannot be used. The message is written for the visitor."""


def clean_pattern(text: str) -> str:
    """Check a pattern such as "A-e-t" and return it in lower case."""
    pattern = remove_accents(text.strip())
    if not re.fullmatch("[a-z-]+", pattern):
        raise InvalidQuery("Use only letters, and - for each unknown letter.")
    return pattern


def clean_letters(text: str) -> str:
    """Check the letters for an anagram. Spaces and apostrophes are ignored."""
    letters = re.sub(r"[\s'’]", "", remove_accents(text))
    if not re.fullmatch("[a-z]+", letters):
        raise InvalidQuery("Use only letters. Spaces and apostrophes are ignored.")
    return letters


def anagram_key(letters: str) -> str:
    """Two words are anagrams exactly when their sorted letters are the same."""
    return "".join(sorted(letters))


class WordIndex:
    """The word list, arranged so that each kind of search is fast.

    Building it is slow, so do it once and reuse it. Each group keeps the order of
    the word list, so results come out with the most common words first.
    """

    def __init__(self, entries: Iterable[Entry]):
        self._by_length: defaultdict[int, list[Entry]] = defaultdict(list)
        self._by_key: defaultdict[str, list[Entry]] = defaultdict(list)
        for entry in entries:
            self._by_length[len(entry.letters)].append(entry)
            self._by_key[anagram_key(entry.letters)].append(entry)

    def match_pattern(self, text: str) -> list[Entry]:
        """Find words that fit a pattern: "a-e-t" finds "agent" and "alert"."""
        pattern = clean_pattern(text)
        # In a regular expression, "." means "any one character".
        regex = re.compile(pattern.replace("-", "."))
        # .get does not add an empty group for a new length, unlike [].
        same_length = self._by_length.get(len(pattern), [])
        return [entry for entry in same_length if regex.fullmatch(entry.letters)]

    def find_anagrams(self, text: str) -> list[Entry]:
        """Find single words that use every letter once: "listen" finds "silent"."""
        letters = clean_letters(text)
        matches = self._by_key.get(anagram_key(letters), [])
        # A word is not an anagram of itself.
        return [entry for entry in matches if entry.letters != letters]
