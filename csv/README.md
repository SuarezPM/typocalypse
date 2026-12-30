# csv

For everyone who takes tables from a spreadsheet, a bank or a database, or hands them one: CSV text by
[RFC 4180](https://www.rfc-editor.org/rfc/rfc4180), read into records of fields and written from them.

```rust
use csv::{read, write, Separator};

#[unconfined]
fn main() {
    let text = b"name,note\r\nAda,\"likes \"\"quotes\"\", and commas\"\r\n";
    match read(text, Separator::Comma) {
        Ok(records) => {
            for record in &records {
                for field in record {
                    print!("[{}] ", std::str::from_utf8(field).unwrap_or("?"));
                }
                println!("");
            }
            let again = write(&records, Separator::Semicolon);
            print!("{}", std::str::from_utf8(&again).unwrap_or("?"));
        }
        Err(error) => println!("{:?}", error),
    }
}
```

It prints:

```text
[name] [note] 
[Ada] [likes "quotes", and commas] 
name;note
Ada;"likes ""quotes"", and commas"
```

## Functions

- `read(text: &[u8], separator: Separator) -> Result<Vec<Vec<Vec<u8>>>, Error>`: the records, each a list of fields.
- `write(records: &[Vec<Vec<u8>>], separator: Separator) -> Vec<u8>`: the text. Each record ends with CR LF, and a field
  gets quotes only if it needs them.
- `Separator`: `Comma`, `Semicolon` (as spreadsheets write in much of Europe), `Tab` or `Pipe`.
- `Error`: `QuoteInField`, `TextAfterQuote` or `QuoteNotClosed`, each with the index of the byte. For a quote that is never
  closed it is the quote that opens the field, so you find the place and not just the end of the file.

## What counts as CSV here

- A record ends with CR LF, CR or LF, or with the text. The last one needs no line end.
- An empty line is a record with one empty field, as the grammar of the RFC has it. An empty text has no record.
- Spaces belong to the field. Fields are bytes, so any encoding passes through; a byte order mark stays in the first field.
- Records may differ in their number of fields. The first record is not treated as a header.

## What is proven

Rattle Foundation 0.1.0-preview.4 accepts the package without an axiom and without an unproven part. No function panics,
every function ends, none does any IO, and each takes every value of its types.

- `read` gives exactly the records, or exactly the error with its place, that [the specification](specs/Lib.antt) says, for
  every text.
- `write` gives exactly the text that it says.
- **`read` of what `write` gives is `Ok` of the same records**, for every table whose records all have a field and for
  every separator. It is the clause `reads_back` of `write`. A record without a field has no text of its own: it is
  written as an empty line.

## How it was tested

On 100,000 random texts against a reader written separately in Python from the RFC, and against Python's `csv` module on the
valid ones. The examples of the RFC are checked with the proofs, in `proofs/Examples.antt`. Five errors planted in the code
were all refused by the prover.

## License

MIT or Apache-2.0, as you like.

The code and its proofs were written with an AI agent, Claude, and tested as the section "How it was tested" says.
