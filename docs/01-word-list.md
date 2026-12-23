# Step 1: the word list

Every search in the app looks through one file, [`public/words.txt`](../public/words.txt).
This page explains what is in it, how it is made and how the browser reads it.

## The journey of a word

1. **SCOWL**, the collection published at <https://wordlist.aspell.net/>, is a folder of over 300
   small files. Each is named by spelling, kind and level, such as `british-words.35`.
2. **`tools/build-wordlist.js`** runs on your computer. It picks the files we want, removes
   duplicates and writes `public/words.txt`. You only run it to change the list.
3. **`public/js/wordlist.js`** runs in the visitor's browser. It downloads `words.txt` and turns it
   into a JavaScript array for the search code to use.

This is called a *build step*: slow, fiddly work is done once, in advance, so that visitors get a
file that is ready to use. Everything in `public/` is meant to be served to visitors. Everything
else stays in the repository.

## The file format

    #10
    a
    abilities
    ...
    #20
    aardvark
    ...

A line starting with `#` gives the level of the words below it. Level 10 is everyday vocabulary and
80 is very obscure. Because common words come first, a search that reads from top to bottom finds
the likeliest answers first.

The file is 2.8 MB, but web servers compress text as they send it. It is about 0.86 MB with gzip or
0.73 MB with Brotli. We could make it smaller by storing only the letters that differ from the
previous word (about 0.59 MB with gzip), but then you could no longer open the file and read it.

The format is plain UTF-8 text and does not depend on JavaScript. If searches end up running on a
server instead of in the browser, Python can read the same file:

    level = 0
    words = []
    with open("public/words.txt", encoding="utf-8") as file:
        for line in file.read().splitlines():
            if line.startswith("#"):
                level = int(line[1:])
            else:
                words.append((line, level))

## What is in the list

| Decision | Reason |
| --- | --- |
| Levels 10 to 80, not 95 | SCOWL says many level 95 words would not be considered valid English. |
| British, American, Canadian and Australian spellings | A setter may use any of them. |
| Names of people and places, up to level 70 | They are common crossword answers. Level 80 names are mostly surnames and small US towns. |
| Contractions such as `o'clock` | They are written in the grid without the apostrophe. |
| No possessives such as `dog's` | They have the same letters as `dogs`. |
| No abbreviations | They would flood multi-word anagrams. SCOWL also files a few everyday words here, such as `admin` and `bro`, so those are missing. |
| One entry for each set of letters in order | `polish` and `Polish` fill the same squares. We keep the more common form, and if they tie, the lower-case one. |

SCOWL contains single words only, so phrases such as `ice cream` are not in the list.

## Two versions of each word

The browser gives each word three properties:

    { word: "café", letters: "cafe", level: 20 }

`word` is what we show and `letters` is what we search. The function `lettersOf` does the
conversion. The build script uses the same function, so the two can never disagree.

## Rebuilding the list

You need [Node.js](https://nodejs.org/) 20 or later, which runs JavaScript outside a browser.
From the repository folder:

    curl -L -o /tmp/scowl.tar.gz https://downloads.sourceforge.net/wordlist/scowl-2020.12.07.tar.gz
    shasum -a 256 /tmp/scowl.tar.gz
    tar -xzf /tmp/scowl.tar.gz -C /tmp
    node tools/build-wordlist.js /tmp/scowl-2020.12.07
    npm test

The second command prints a fingerprint of the download, which should be
`5587667caa20c4891390c2d42dbb4d5c4c3f41bee77af1457ece3ba23fb859cc`. The last one checks that the
list still has the properties described above.

To change what is included, edit `MAX_LEVEL` near the top of `tools/build-wordlist.js`.

Version 2020.12.07 is the last release in this format. Its successor, the English Speller Database,
has no official database release yet.

## Licence

SCOWL is free to use and redistribute if its copyright notice goes with it. The notice is in
[`public/words-licence.txt`](../public/words-licence.txt). The MIT licence on the rest of this
repository does not cover the word list.
