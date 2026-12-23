# Step 2: the search API

This step adds a small Python program that answers two kinds of question about the
[word list](01-word-list.md): which words fit a pattern, and which words are anagrams of some
letters. This page shows how to run it, then explains how it works.

An *API* is a way for programs to ask each other for things. Here, a web page will send a request
to an address such as `/api/pattern?q=a-e-t` and get back plain data to display. That data is
*JSON*, a text format that looks much like Python dictionaries and lists.

## Running it

You need Python 3.11 or later (`python3 --version` tells you which you have). From the repository
folder:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements-dev.txt
    uvicorn api.main:app --reload

The first two lines make a *virtual environment*, a private folder of packages, so this project
cannot interfere with your others. Next time you only need the second and last lines.

Leave the last command running and try these in your browser:

- <http://localhost:8000/api/pattern?q=a-e-t>
- <http://localhost:8000/api/anagram?q=listen>
- <http://localhost:8000/docs>, a page FastAPI makes from the code, where you can try each search

`localhost` means your own computer, so nobody else can see it. `--reload` restarts the server
whenever you save a change to the code. Press Ctrl+C to stop it.

## The journey of a request

When you open `/api/anagram?q=listen&limit=2`:

1. **Uvicorn**, the web server, receives the request and passes it to FastAPI. Uvicorn handles the
   network connection, so our code never has to.
2. **FastAPI** finds the function marked `@app.get("/api/anagram")` in
   [`api/main.py`](../api/main.py). It reads the function's type hints, checks that `q` and `limit`
   fit them, and calls it.
3. **`WordIndex.find_anagrams`** in [`api/search.py`](../api/search.py) finds the matching words.
4. **FastAPI** turns the result into JSON and sends it back:

       {
         "total": 5,
         "results": [
           {"word": "silent", "level": 20},
           {"word": "enlist", "level": 35}
         ]
       }

`total` counts every match, while `results` stops at `limit` (100 unless you ask for another
number). `level` is how common the word is, from 10 (everyday) to 80 (obscure).

Handling the web and searching are separate jobs, in separate files. `search.py` knows nothing about
the web, so it can be tested and timed on its own.

## How the searches work

The simplest approach is to compare the query with every word in turn. We avoid that by arranging
the words into groups once, when the server starts. This arrangement is called an *index*, and it
does the same job as the index of a book.

### Anagrams

Two words are anagrams exactly when their letters are the same once sorted:

    listen -> eilnst
    silent -> eilnst

So `WordIndex` builds a dictionary from sorted letters to words. To search, it sorts the letters
you typed and looks them up. Python can go straight to a dictionary entry without looking at the
others, so this takes about the same time however long the word list is.

### Patterns

`WordIndex` also groups words by length. For `a-e-t` it looks only at the five-letter words, about
13,000 of the 272,534. It turns the pattern into the *regular expression* `a.e.t`, where `.`
matches any one character, and keeps the words that fit.

### Was it worth it?

Times for one search, measured on the cloud machine where this was written. Yours will differ, but
the ratios should be similar.

| Search | Checking every word | Using the index |
| --- | --- | --- |
| Anagrams of `listen` | 109 ms | 0.002 ms |
| Pattern `a-e-t` | 19 ms | 1 ms |

The price is a slower start (about 0.7 seconds to read the file and build the index) and memory
(about 115 MB for the whole Python process). Both will matter on Cloud Run, which starts the
program when somebody visits after a quiet spell.

## What you can type

| | Allowed | Notes |
| --- | --- | --- |
| Pattern | Letters and `-` | Each `-` is one unknown letter. |
| Anagram | Letters, spaces and apostrophes | Spaces and apostrophes are ignored, so you can paste words from a clue. Unknown letters are not supported. |

Capitals and accents make no difference in either. The word you typed is left out of its own
anagrams.

The number sent with every reply, called a *status code*, says how the request went:

- **200**: it worked, even if no words were found.
- **400**: the text cannot be searched, such as `a1`. Our code sends this, with a message to show
  the visitor.
- **422**: the request does not fit the type hints, such as a missing `q`, one over 50 characters,
  or a `limit` over 1000. FastAPI sends this before our code runs.

## Testing it

    python -m pytest

- [`tests/test_search.py`](../tests/test_search.py) uses a list of nine words, so you can work out
  every right answer by eye.
- [`tests/test_api.py`](../tests/test_api.py) sends requests to the whole app with the real word
  list. It does not need the server to be running.

## The files

| File | Job |
| --- | --- |
| `api/wordlist.py` | Reads `public/words.txt` |
| `api/search.py` | Checks what was typed and searches |
| `api/main.py` | Connects the searches to the web |
| `requirements.txt` | Packages needed to run the app |
| `requirements-dev.txt` | Those, plus the packages for testing |

The versions in the requirements files are fixed, so the app behaves the same on your computer and
on the server.

`letters_of` in `api/wordlist.py` repeats the rule in `public/js/wordlist.js`, which the script that
builds the word list uses. If you change one, change the other.

## What it cannot do yet

It finds only anagrams that are a single word. Given `dirtyroom` it finds `dormitory`, but given
`dormitory` it cannot find `dirty room`, because no single entry in the index has all those
letters. The letters have to be shared out between several words, and there are a great many ways to
do that. That is the next search to write.
