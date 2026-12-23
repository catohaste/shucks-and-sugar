"""Tests for the word list and searches, using a tiny list so the answers are obvious."""

import pytest

from api.search import InvalidQuery, WordIndex
from api.wordlist import Entry, letters_of, load_word_list, parse_word_list

SMALL_LIST = """\
#10
agent
listen
pairs
silent
#35
alert
enlist
o'clock
#50
Paris
café
"""


@pytest.fixture
def index():
    return WordIndex(parse_word_list(SMALL_LIST))


def words(entries):
    return [entry.word for entry in entries]


@pytest.mark.parametrize(
    ("word", "letters"),
    [("café", "cafe"), ("o'clock", "oclock"), ("Paris", "paris"), ("smørrebrød", "smorrebrod")],
)
def test_letters_of_keeps_only_what_goes_in_the_grid(word, letters):
    assert letters_of(word) == letters


def test_each_word_gets_the_level_of_the_heading_above_it():
    assert parse_word_list("#10\ncat\n#50\nParis\n") == [
        Entry("cat", "cat", 10),
        Entry("Paris", "paris", 50),
    ]


def test_the_real_word_list_loads():
    entries = load_word_list()
    assert len(entries) > 200_000
    assert {entry.level for entry in entries} == {10, 20, 35, 40, 50, 55, 60, 70, 80}


@pytest.mark.parametrize(
    ("pattern", "expected"),
    [
        ("a-e-t", ["agent", "alert"]),
        ("A-E-T", ["agent", "alert"]),
        ("agent", ["agent"]),
        ("caf-", ["café"]),
        ("o-----", ["o'clock"]),
        ("a-e-", []),  # the length must match exactly
        ("--------------------", []),
    ],
)
def test_pattern(index, pattern, expected):
    assert words(index.match_pattern(pattern)) == expected


@pytest.mark.parametrize(
    ("letters", "expected"),
    [
        ("tinsel", ["listen", "silent", "enlist"]),  # most common first
        ("listen", ["silent", "enlist"]),  # but not the word itself
        ("Pairs", ["Paris"]),
        ("lock co", ["o'clock"]),
        ("liste", []),  # every letter must be used
        ("listenn", []),  # and only as often as it is given
    ],
)
def test_anagram(index, letters, expected):
    assert words(index.find_anagrams(letters)) == expected


@pytest.mark.parametrize("text", ["", " ", "a.e", "a e", "a1", "ж"])
def test_pattern_rejects_other_characters(index, text):
    with pytest.raises(InvalidQuery):
        index.match_pattern(text)


@pytest.mark.parametrize("text", ["", " ", "a-e", "a1", "ж"])
def test_anagram_rejects_other_characters(index, text):
    with pytest.raises(InvalidQuery):
        index.find_anagrams(text)
