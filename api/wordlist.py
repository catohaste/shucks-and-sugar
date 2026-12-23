"""Reads public/words.txt. The file format is explained in docs/01-word-list.md."""

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

WORDS_FILE = Path(__file__).parent.parent / "public" / "words.txt"


@dataclass(frozen=True, slots=True)
class Entry:
    word: str  # how to show the word, e.g. "café" or "Paris"
    letters: str  # what goes in the grid, e.g. "cafe" or "paris"
    level: int  # how common it is: 10 (everyday) to 80 (obscure)


def remove_accents(text: str) -> str:
    """Lower-case the text and swap accented letters for plain ones: "Café" -> "cafe"."""
    # NFD splits "é" into "e" plus a separate accent mark, which we then drop.
    split = unicodedata.normalize("NFD", text)
    plain = "".join(char for char in split if not unicodedata.combining(char))
    # ø is a letter of its own, so NFD leaves it alone.
    return plain.lower().replace("ø", "o")


def letters_of(word: str) -> str:
    """Reduce a word to the letters a-z that you would write in a crossword.

    This must give the same answer as lettersOf in public/js/wordlist.js, which is
    used to build the word list.
    """
    return re.sub("[^a-z]", "", remove_accents(word))


def parse_word_list(text: str) -> list[Entry]:
    """Turn the contents of words.txt into entries, most common first."""
    entries = []
    level = 0
    for line in text.splitlines():
        if line.startswith("#"):
            level = int(line[1:])
        elif line:
            entries.append(Entry(word=line, letters=letters_of(line), level=level))
    return entries


def load_word_list(path: Path = WORDS_FILE) -> list[Entry]:
    return parse_word_list(path.read_text(encoding="utf-8"))
