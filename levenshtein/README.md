# levenshtein

For everyone whose program takes names from people: commands, options, keys of a configuration, cities. When a name is
unknown, tell the user which known one they probably meant.

```rust
use levenshtein::{closest, distance};

#[unconfined]
fn main() {
    let commands = ["commit", "checkout", "submit", "status"];
    let typed = "sbumit";
    match closest(typed, &commands, 2) {
        Some(index) => println!("Unknown command `{}`. Did you mean `{}`?", typed, commands[index]),
        None => println!("Unknown command `{}`.", typed),
    }
    println!("{}", distance("kitten", "sitting"));
}
```

It prints:

```text
Unknown command `sbumit`. Did you mean `submit`?
3
```

## Functions

- `distance(one: &str, other: &str) -> usize`: the least number of characters to put in, leave out or replace that makes one
  text of the other.
- `closest(word: &str, choices: &[&str], limit: usize) -> Option<usize>`: the index of the closest choice, if it is at most
  `limit` edits away. The first wins a tie. A third of the word's length is a good limit to start with.

This is the distance of [Levenshtein (1966)](https://en.wikipedia.org/wiki/Levenshtein_distance), so two characters that
changed places count as two edits. A character is a Unicode scalar value: `é` in one code point is one character, and with a
combining accent it is two. Capitals differ from small letters. The time grows with the product of the two lengths.

## What is proven

Rattle Foundation 0.1.0-preview.4 accepts the package without an axiom and without an unproven part. No function panics,
every function ends, none does any IO, and each takes every value of its types.

The contracts say what the number means, not just how to compute it:

- `enough`: that many edits do make one text of the other.
- `least`: **no smaller number of edits does**, whatever the edits are.
- `is_closest`: the choice that `closest` returns is within the limit, no other is closer, and none before it is as close; if
  it returns `None`, every choice is beyond the limit.

`Edit` and `Becomes`, which these clauses speak of, take a few lines in [the specification](specs/Lib.antt).

## How it was tested

On 20,000 random lists of texts with characters of one to four bytes against a separate version in Python. Five errors
planted in the code were all refused by the prover.

## License

MIT or Apache-2.0, as you like.

The code and its proofs were written with an AI agent, Claude, and tested as the section "How it was tested" says.
