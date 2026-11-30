# The tables behind the slides

Two tables, tab-separated, UTF-8, one header line. They let a reader go from any sentence on a slide to the page it rests on.

## sentences.tsv (513 rows)

One row for every sentence, label, date and number the 14 slides print.

| column | what it holds |
|---|---|
| `slide` | the slide, 1 to 14 |
| `where` | the place on the slide: headline, deck, story 1, a figure label, a date on the strip, the map |
| `sentence` | the words as the slide prints them |
| `how` | how the words relate to the account: shortened (391); the deck’s own words (88); joined (28); word for word (6). “The deck’s own words” are labels, keys and lines such as “Next:”, which state nothing about the story |
| `taken_from` | Part 0 of the account (its summary), the account, or the table of sources |
| `account_passage` | the passage of the account the words were written from; several passages are separated by “ \| ” |
| `facts` | the numbers of the facts behind the passage, separated by spaces; each is a `fact_id` in sources.tsv |

The account is the longer written record the slides were made from. All of it is published in `account/`: its short
part, Part 0, its long part (Parts 1 to 5 and two appendices) and its supplement, each with the facts it cites; this
column quotes the passages the slides rest on. The slides were made from the account as it stood on November 27, 2026; on November 28 every quoted
passage was tested against the account as corrected since, and all still stood.

## sources.tsv (845 rows, 387 facts, 611 pages)

One row for each page a fact rests on. A fact resting on three pages has three rows.

| column | what it holds |
|---|---|
| `fact_id` | the fact’s number |
| `fact` | the fact, as the account states it |
| `basis` | what kind of support the page gives: `document` (400); `named` (243); `outlet` (111); `unnamed` (90); `company_statement` (1). `document`: an official or company document, or a page quoting it; `named`: a statement by a named person or body; `outlet`: a press report in the outlet’s own voice; `unnamed`: a press report citing unnamed sources; `company_statement`: a company’s own statement |
| `date` | the date of the page or of the event it reports |
| `site`, `address` | where the page is |
| `page_words` | the words of the page the fact rests on, quoted briefly, in the page’s language |
| `copy_saved_utc`, `copy_bytes`, `copy_sha256` | when the copy that was read was saved, its size and its SHA-256 fingerprint |
| `copy_fetched_from` | the address the copy came from, where that is not the page’s own (an Internet Archive capture, for example) |

On the slides a filled mark or solid line stands for `document`, `named` and `company_statement`; an open mark or dashed line for
`outlet` and `unnamed`.

The saved copies themselves are not here: news reports belong to their publishers. To check a row, open the address and find the
words; if the page has changed or gone, look for a capture of the address at web.archive.org near `copy_saved_utc`.
