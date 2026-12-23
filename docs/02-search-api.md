# Step 2: the search API

This step adds a Python program that searches the [word list](01-word-list.md) in two ways: for
words that fit a pattern, and for words that are anagrams of a set of letters. This page describes
how to run the program and how it works.

An *API* (application programming interface) allows one program to request data from another. Here,
a web page will send a request to an address such as `/api/pattern?q=a-e-t` and receive the results
as *JSON*, a text format for structured data that resembles Python dictionaries and lists.

## Running the server

Python 3.11 or later is required (`python3 --version` shows the installed version). From the
repository folder:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements-dev.txt
    uvicorn api.main:app --reload

The first two commands create and activate a *virtual environment*, which keeps this project's
packages separate from those of other projects. After the first time, only the second and last
commands are needed.

While the server is running, these addresses are available in a browser:

- <http://localhost:8000/api/pattern?q=a-e-t>
- <http://localhost:8000/api/anagram?q=listen>
- <http://localhost:8000/docs>, a page that FastAPI generates from the code, where each search can be
  tested

`localhost` refers to your own computer, and the server is not accessible from other machines. The
`--reload` option restarts the server whenever the code changes. Press Ctrl+C to stop it.

## How a request is handled

For a request to `/api/anagram?q=listen&limit=2`:

1. **Uvicorn**, the web server, manages the network connection. It receives the request and passes
   it to FastAPI.
2. **FastAPI** finds the function marked `@app.get("/api/anagram")` in
   [`api/main.py`](../api/main.py). It checks `q` and `limit` against the function's type hints, then
   calls the function.
3. **`WordIndex.find_anagrams`** in [`api/search.py`](../api/search.py) finds the matching words.
4. **FastAPI** converts the result to JSON and returns it:

       {
         "total": 5,
         "results": [
           {"word": "silent", "level": 20},
           {"word": "enlist", "level": 35}
         ]
       }

`total` is the number of matches, while `results` contains at most `limit` of them (100 by default).
`level` indicates how common the word is, from 10 (everyday) to 80 (obscure).

The code that handles web requests is separate from the code that searches. `search.py` does not
depend on FastAPI, so it can be tested and timed independently.

## How the searches work

Comparing the query with every word in the list would be slow. Instead, the words are grouped once,
when the server starts, so that each search examines only the relevant group. This arrangement is
called an *index*.

### Anagrams

Two words are anagrams exactly when their sorted letters are the same:

    listen -> eilnst
    silent -> eilnst

`WordIndex` builds a dictionary that maps sorted letters to words. A search sorts the letters in the
query and looks up the result. A dictionary lookup does not examine the other entries, so the time
it takes is almost independent of the length of the word list.

### Patterns

`WordIndex` also groups words by length. A search for `a-e-t` examines only the five-letter words,
about 13,000 of the 272,534. The pattern is converted to the *regular expression* `a.e.t`, where `.`
matches any one character, and the words that match are returned.

### Performance

The table shows the time for one search, measured on a cloud machine. Times on other machines will
differ, but the ratios should be similar.

| Search | Checking every word | Using the index |
| --- | --- | --- |
| Anagrams of `listen` | 109 ms | 0.002 ms |
| Pattern `a-e-t` | 19 ms | 1 ms |

The index increases the start-up time (about 0.7 seconds to read the file and build the index) and
the memory used (about 115 MB for the whole Python process). Both are relevant to Cloud Run, which
can stop the program when there are no requests and start it again when one arrives.

## Accepted input

| Search | Allowed characters | Notes |
| --- | --- | --- |
| Pattern | Letters and `-` | Each `-` represents one unknown letter. |
| Anagram | Letters, spaces and apostrophes | Spaces and apostrophes are ignored, so words can be pasted from a clue. Unknown letters are not supported. |

Neither search distinguishes between capital and lower-case letters, or between accented and plain
letters. Anagram results exclude the word that was entered.

Each response includes a *status code*:

- **200**: the search succeeded, even if it found no words.
- **400**: the text contains characters that cannot be searched, such as `a1`. The code in
  `api/main.py` returns this with a message to show to the user.
- **422**: the request does not satisfy the type hints. For example, `q` is missing or longer than 50
  characters, or `limit` is over 1000. FastAPI returns this before calling the function.

## Testing

    python -m pytest

- [`tests/test_search.py`](../tests/test_search.py) tests the searches with a list of nine words, so
  the expected results are easy to verify.
- [`tests/test_api.py`](../tests/test_api.py) sends requests to the complete app, using the full word
  list. The server does not need to be running.

## Files

| File | Purpose |
| --- | --- |
| `api/wordlist.py` | Reads `public/words.txt` |
| `api/search.py` | Validates the input and performs the searches |
| `api/main.py` | Makes the searches available over the web |
| `requirements.txt` | Packages needed to run the app |
| `requirements-dev.txt` | The same packages, plus those needed for testing |

The requirements files specify exact versions, so that the app uses the same versions of these
packages on every machine.

`letters_of` in `api/wordlist.py` implements the same rule as `lettersOf` in
`public/js/wordlist.js`, which is used to build the word list. A change to one must also be made to
the other.

## Limitations

Only single-word anagrams are supported. A search for `dirtyroom` finds `dormitory`, but a search for
`dormitory` does not find `dirty room`, because no single entry in the index contains all of those
letters. Finding such answers requires dividing the letters between several words, and the number of
possible divisions is very large. This search will be added in a later step.
