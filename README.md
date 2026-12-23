# Shucks and Sugar

A web app to help people solve crosswords, by finding anagrams and words that fit a pattern such as
`a-e-t`. It is under development.

Each step of the build is explained in `docs`:

1. [The word list](docs/01-word-list.md)
2. [The search API](docs/02-search-api.md), including how to run it

Run the tests with `python -m pytest` (search API) and `npm test` (word list).

## Licence

The code and guides are under the [MIT licence](LICENSE). The word list, `public/words.txt`, is not:
it is built from SCOWL and has [its own copyright notices](public/words-licence.txt), which must stay
with it.
