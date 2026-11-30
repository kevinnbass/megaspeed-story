# The account: Part 0

`PART0.md` is the short account the 14 slides were made from. A slide's last line, such as "In the account: 0.2, point 8", names a
section and point of this file.

| file | what it holds |
|---|---|
| `PART0.md` | Part 0, word for word as it stood on November 29, 2026, under an opening note that says what is and is not published |
| `facts.tsv` | 6,683 rows for the 3609 fact numbers Part 0 cites: the fact, the page's words, address and date, the saved copy's time, size and SHA-256 (the columns of `data/sources.tsv`) |
| `saved_pages.tsv` | 528 saved copies named in Part 0 (79) or in its tables: address, when and how saved, size, SHA-256 |
| `tables/sec_sweep_insiders.tsv` | every line of the 25 insider forms filed from August 1 to November 23, 2026 (0.2, point 5) |
| `tables/nvda_insider_forms_all.tsv` | every line of the 433 ownership forms from January 2023 to November 23, 2026 (0.2, point 20) |
| `tables/nvda_insider_plans.tsv` | every trading plan the company's reports list (0.2, point 20) |
| `tables/smci_revenue_by_geography.tsv` | Super Micro's net sales by country shipped to, by quarter (0.2, point 11) |
| `tables/vanegas_tables_vs_forms.tsv` | the complaint's tables of sales set against the forms, line by line (0.2, point 21) |
| `tables/cantor_13f_nvda_20261127.tsv` | every Nvidia row of Cantor Fitzgerald's Form 13F reports (0.2, point 22) |

Not here: Parts 1 to 5, the appendices and the supplement (not yet published), and the saved copies of the pages (news reports belong
to their publishers; official documents can be fetched from the addresses given).

To check a statement: find its fact number in `facts.tsv` or its saved-page name in `saved_pages.tsv`, open the address, and find the
words. If a page has changed or gone, look for a capture of the address at web.archive.org near the time in the row.
