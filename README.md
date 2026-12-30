# Typocalypse

**Your typos end here. Proved.**

A small [Rattle](https://github.com/rattle-foundation/rattle) program that finds the known word closest to each word typed
wrongly, and writes the pairs as CSV:

```
biuld,build
chekc,check
porve,prove
tset,test
"say ""hi"" twice","say ""hi"", twice"
```

## What is proved

`report` returns a text with this contract:

```rattle
fn report(words: &[&str], choices: &[&str], limit: usize) -> Vec<u8>
    ensures { read_csv Comma result ≡ Ok (specs.rows limit choices.now words.now) }
```

Whatever the words contain, quotes, commas and line ends included, reading the text back gives exactly one row for each
word: the word, and its closest choice within `limit` edits, or an empty field. The first of two equally close choices
wins.

That rests on two libraries with proofs of their own, which are in this repository with their code and proofs unchanged:

- [`csv`](https://rattlebell.com/packages/csv) 0.1.1: what it writes, it reads back.
- [`levenshtein`](https://rattlebell.com/packages/levenshtein) 0.1.1: the distance is the least number of edits, and the
  choice is the closest.

`main`, which prints the example, promises nothing.

## Run it

```
cargo-rattle prove
cargo-rattle test
cargo-rattle run        # prints expected.txt
```

It needs nothing but `std`, opens no files and uses no network. Checked with Rattle Foundation 0.1.0-preview.4 on x86-64
Linux.

## Break it

Each of these changes is refused by `cargo-rattle prove`:

| Change | Tests |
|---|---|
| leave `\|\| byte == 13` out of `needs_quotes` in `csv/src/lib.rt` | **all pass** |
| `edits < least` → `edits <= least` in `levenshtein/src/lib.rt` | 1 of 4 fails |
| `choices[i]` → `choices[choices.len() - 1 - i]` in `demo/src/main.rt` | 1 of 4 fails |

## License

`demo/` is under Apache 2.0 (`LICENSE`). The two libraries are under MIT or Apache 2.0, as you like.

Written with an AI agent, Claude.
