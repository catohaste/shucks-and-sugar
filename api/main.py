"""The web API: turns web requests into searches, and results into JSON.

Run it from the repository folder with:  uvicorn api.main:app --reload
"""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from api.search import InvalidQuery, WordIndex
from api.wordlist import Entry, load_word_list

app = FastAPI(title="Shucks and Sugar")

# This runs once, when the server starts. Every request then shares the same index.
index = WordIndex(load_word_list())


class Word(BaseModel):
    word: str
    level: int


class SearchResults(BaseModel):
    total: int  # how many words were found, which can be more than are listed
    results: list[Word]


# These describe the parameters that both searches take. FastAPI checks each request
# against them, and answers with an error if it does not fit.
SearchText = Annotated[str, Query(min_length=1, max_length=50)]
Limit = Annotated[int, Query(ge=1, le=1000, description="The most words to list")]


def to_results(entries: list[Entry], limit: int) -> SearchResults:
    listed = [Word(word=entry.word, level=entry.level) for entry in entries[:limit]]
    return SearchResults(total=len(entries), results=listed)


@app.get("/api/pattern")
def pattern(q: SearchText, limit: Limit = 100) -> SearchResults:
    """Find words that fit a pattern, with - for each unknown letter, such as a-e-t."""
    try:
        return to_results(index.match_pattern(q), limit)
    except InvalidQuery as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/api/anagram")
def anagram(q: SearchText, limit: Limit = 100) -> SearchResults:
    """Find single words that use all of the letters given, such as listen."""
    try:
        return to_results(index.find_anagrams(q), limit)
    except InvalidQuery as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
