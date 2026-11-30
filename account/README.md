# The account

The written account the 14 slides were made from: a short part (Part 0), a long part (Parts 1 to 5 and two appendices) and a
supplement. A slide's last line, such as "In the account: 0.2, point 8", names a section and point of Part 0. The site shows them
as pages: Part 0 (`index.html`), the whole account (`whole/`) and the supplement (`supplement/`), built from the files below by
`build/account.py`.

| file | what it holds |
|---|---|
| `PART0.md` | Part 0, word for word as it stood on November 29, 2026, under an opening note that says what is published |
| `ACCOUNT.md` | the whole account: Part 0, Parts 1 to 5 and the two appendices, word for word as they stood on November 29, 2026, with Appendix B rewritten to point into this repository |
| `SUPPLEMENT.md` | the supplement: what the pages read last add to Parts 1 to 5, grouped by period and topic; its opening note says how it was checked |
| `facts.tsv` | 6,672 rows for the 3,606 fact numbers the account cites: the fact, the page's words, address and date, the saved copy's time, size and SHA-256 (the columns of `data/sources.tsv`) |
| `supplement_facts.tsv` | 30,044 rows for the 23,130 fact numbers the supplement cites, in the same columns |
| `saved_pages.tsv` | 528 saved copies named in the account or the supplement (79) or in the tables: address, when and how saved, size, SHA-256 |
| `tables/sec_sweep_insiders.tsv` | every line of the 25 insider forms filed from August 1 to November 23, 2026 (0.2, point 5) |
| `tables/nvda_insider_forms_all.tsv` | every line of the 433 ownership forms from January 2023 to November 23, 2026 (0.2, point 20) |
| `tables/nvda_insider_plans.tsv` | every trading plan the company's reports list (0.2, point 20) |
| `tables/smci_revenue_by_geography.tsv` | Super Micro's net sales by country shipped to, by quarter (0.2, point 11) |
| `tables/vanegas_tables_vs_forms.tsv` | the complaint's tables of sales set against the forms, line by line (0.2, point 21) |
| `tables/cantor_13f_nvda_20261127.tsv` | every Nvidia row of Cantor Fitzgerald's Form 13F reports (0.2, point 22) |

Not here: the saved copies of the pages (news reports belong to their publishers; official documents can be fetched from the
addresses given), the drafts and the readers' verdicts on each sentence, and the report of November 19, 2026 that the account
continues.

To check a statement: find its fact number in `facts.tsv` or `supplement_facts.tsv`, or its saved-page name in `saved_pages.tsv`,
open the address, and find the words. If a page has changed or gone, look for a capture of the address at web.archive.org near the
time in the row.
