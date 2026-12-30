<a href="demo/src/main.rt"><img src="assets/typocalypse.svg" width="100%" alt="TYPOCALYPSE, written on eleven white keys on blue. A wrong letter falls out and the right one takes its place, then one letter too many falls out, then a missing one drops in"></a>

**Your typos end here. Proved.**

You have a list of words you know and a list of words that somebody typed. This small [Rattle](https://github.com/rattle-foundation/rattle) program finds the known word closest to each typed one and writes the pairs as CSV. It comes with machine-checked proofs that the CSV says exactly that.

<a href="https://github.com/rattle-foundation/rattle"><img src="assets/badge-preview.svg" height="26" alt="Checked with Rattle Foundation 0.1.0-preview.4"></a>
<a href="https://rattlebell.com/packages/csv"><img src="assets/badge-csv.svg" height="26" alt="csv 0.1.1 on rattlebell"></a>
<a href="https://rattlebell.com/packages/levenshtein"><img src="assets/badge-levenshtein.svg" height="26" alt="levenshtein 0.1.1 on rattlebell"></a>

## One run

One edit replaces a letter, leaves one out or puts one in. The example takes eight words and six choices, and allows two edits:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/run-dark.svg">
  <img src="assets/run-light.svg" width="100%" alt="The edits between each of eight words and each of six choices. biuld is 2 from build, chekc 2 from check, porve 2 from prove, tset 2 from test, and say &quot;hi&quot; twice is 1 from say &quot;hi&quot;, twice. The empty word, publish and größe have no choice within 2 edits">
</picture>

It prints:

```
biuld,build
chekc,check
porve,prove
tset,test
,
publish,
"say ""hi"" twice","say ""hi"", twice"
größe,
8 rows read back, 3 without a suggestion
```

## What is proved

`report` returns that text with this contract:

```rattle
fn report(words: &[&str], choices: &[&str], limit: usize) -> Vec<u8>
    ensures { read_csv Comma result ≡ Ok (specs.rows limit choices.now words.now) }
```

| Question | Answer |
|---|---|
| What is in the text? | Exactly one row for each word: the word, and its closest choice within `limit` edits, or an empty field. |
| And if a word has quotes, commas or line ends? | The text still reads back as exactly those rows, whatever the words contain. |
| And if two choices are equally close? | The first one wins. |
| Is it the closest, or just a close one? | The closest. The distance is the least number of edits, and that is proved too. |

It rests on two libraries with proofs of their own, which are in this repository with their code and proofs unchanged: [`csv`](https://rattlebell.com/packages/csv) 0.1.1, where what it writes, it reads back, and [`levenshtein`](https://rattlebell.com/packages/levenshtein) 0.1.1, where the choice is the closest.

**What isn't proved:** that the closest word is the one you meant. The program only picks from the list you give it. `main`, which prints the example, promises nothing.

## Break it

We broke the program in three ways. The tests let one of them through:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/broken-dark.svg">
  <img src="assets/broken-light.svg" width="100%" alt="Three broken versions. When a carriage return goes without quotes, all 4 tests pass. When the last of two equally close words wins, 1 of 4 fails. When the row gets another choice than the closest, 1 of 4 fails. The prover refuses all three">
</picture>

Try it yourself. `cargo-rattle prove` refuses each of these changes:

| Change | Tests |
|---|---|
| leave `\|\| byte == 13` out of `needs_quotes` in `csv/src/lib.rt` | **all pass** |
| `edits < least` → `edits <= least` in `levenshtein/src/lib.rt` | 1 of 4 fails |
| `choices[i]` → `choices[choices.len() - 1 - i]` in `demo/src/main.rt` | 1 of 4 fails |

## Run it

```
cargo-rattle prove
cargo-rattle test
cargo-rattle run        # prints expected.txt
```

It needs nothing but `std`, opens no files and uses no network. Checked with Rattle Foundation 0.1.0-preview.4 on x86-64 Linux.

## Where things are

| Folder | What is in it |
|---|---|
| [`demo/`](demo) | the program, its tests, its contract and its proofs |
| [`levenshtein/`](levenshtein) | how far apart two texts are, and which choice is the closest |
| [`csv/`](csv) | tables to text and back |
| [`assets/`](assets) | the pictures on this page. The program doesn't need them |

## License

`demo/` is under Apache 2.0 (`LICENSE`). The two libraries are under MIT or Apache 2.0, as you like.

Written with an AI agent, Claude.
