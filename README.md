# The Megaspeed story

**Fourteen slides on Megaspeed International, the Singapore company that the U.S. Commerce Department put on its Entity List with effect from November 23, 2026. The story to November 26, 2026.**

- On a wide screen: https://kevinnbass.github.io/megaspeed-story/ (one slide a screen; scroll, or use the arrow keys)
- On a phone: https://kevinnbass.github.io/megaspeed-story/m/ (the same 14 slides drawn for a narrow screen)

[![Singapore’s Megaspeed is on the Entity List, and no document shows its chips reached mainland China.](slides/01.desktop.png)](https://kevinnbass.github.io/megaspeed-story/)

Slide 1 gives the answer at once. Slides 2 to 13 tell the story in order. Slide 14 is a map of who is linked to whom, and of what each link rests on.

## What nobody has shown

No public document shows that chips sold to Megaspeed reached mainland China, and nobody has shown who ultimately controls Swiftdata, Megaspeed’s owner. Megaspeed denies wrongdoing.

## The 14 slides

**The answer at once**

1. [Singapore’s Megaspeed is on the Entity List, and no document shows its chips reached mainland China.](https://kevinnbass.github.io/megaspeed-story/#s1)

**The story in order**

2. [Singapore’s Megaspeed went from a games subsidiary to the U.S. Entity List.](https://kevinnbass.github.io/megaspeed-story/#s2)
3. [Nvidia’s cloud partner offer followed Alice Huang’s departure from Megaspeed’s board.](https://kevinnbass.github.io/megaspeed-story/#s3)
4. [Megaspeed’s assets surged to US$2.98 billion, and its accounts left depositors unnamed.](https://kevinnbass.github.io/megaspeed-story/#s4)
5. [Speedmatrix bought most of its chips from Aivres, Tripwire reported.](https://kevinnbass.github.io/megaspeed-story/#s5)
6. [The United States and Singapore opened separate inquiries into Megaspeed.](https://kevinnbass.github.io/megaspeed-story/#s6)
7. [Nvidia’s board accepted Jensen Huang’s resignation after the intelligence story broke.](https://kevinnbass.github.io/megaspeed-story/#s7)
8. [The account rates Bessent’s suggestion that Nvidia pressed sales to raise earnings as unsupported.](https://kevinnbass.github.io/megaspeed-story/#s8)
9. [Washington tightened controls on chips used for remote computing abroad.](https://kevinnbass.github.io/megaspeed-story/#s9)
10. [Nvidia reinstated Jensen Huang while its own investigation continued.](https://kevinnbass.github.io/megaspeed-story/#s10)
11. [Washington listed Megaspeed and six others over what it called a significant risk.](https://kevinnbass.github.io/megaspeed-story/#s11)
12. [No public document shows that chips sold to Megaspeed reached mainland China.](https://kevinnbass.github.io/megaspeed-story/#s12)
13. [Congress scheduled interviews and a public hearing on export controls.](https://kevinnbass.github.io/megaspeed-story/#s13)

**The map: what rests on what**

14. [Nobody has shown who ultimately controls Swiftdata or whether chips sold to Megaspeed reached mainland China.](https://kevinnbass.github.io/megaspeed-story/#s14)

## How to read the slides

- A filled mark or a solid line rests on a document or a named statement.
- An open mark or a dashed line rests on a press report. Where a report cites unnamed sources, the slide says so.
- Each slide ends with a line such as “In the account: 0.2, point 8”. The account is the longer written record these slides were made from, and the line names the part of it a slide rests on.

## Check it yourself

Every sentence on the slides can be traced from this repository to the page it rests on, and the two pages can be built again from the files here. `REPRODUCE.md` gives the steps.

- `data/sentences.tsv`: every sentence, label and number the 14 slides print (513 rows), each with the passage of the account it was written from and the numbered facts behind it.
- `data/sources.tsv`: for each of those 387 numbered facts, the words of the page it rests on, the page’s address and date, whether it is a document, a named statement or a press report, and when the copy that was read was saved, with its sha256 (845 rows, 611 pages). `data/README.md` explains the columns.
- `src/`: each slide as a page of its own (`src/slides/`) and the slides’ words as data (`src/deck.json`).
- `build/build.py` writes `index.html`, `m/index.html` and this README from `src/`; on an unchanged checkout it writes the same bytes. `build/check.py` opens the built pages in a browser and compares every slide with its source page. `build/render.py` draws the pictures under `slides/`.

**What is not here, and why.** The saved copies of the pages themselves: news reports belong to their publishers, so the tables give each page’s address and the fingerprint of the copy that was read.

## The account

The slides were made from a longer written account, published here whole: its short part, Part 0, on the site at https://kevinnbass.github.io/megaspeed-story/account/ (text: `account/PART0.md`); the whole account, Part 0 again and then Parts 1 to 5 and two appendices, at https://kevinnbass.github.io/megaspeed-story/account/whole/ (text: `account/ACCOUNT.md`); and its supplement, what the pages read last add to Parts 1 to 5, at https://kevinnbass.github.io/megaspeed-story/account/supplement/ (text: `account/SUPPLEMENT.md`). Part 0 gives the story in order, what documents establish, what nobody has shown, the open questions, what comes next, and how the account was made; Parts 1 to 5 tell the story in full and take the open questions and the sixteen statements one by one.

- `account/facts.tsv`: for each fact number the account cites, the fact, the words of the page it rests on, the page’s address and date, and the time and sha256 of the copy that was read (the columns of `data/sources.tsv`); `account/supplement_facts.tsv` does the same for the supplement.
- `account/saved_pages.tsv`: for each saved copy the account or its tables name (the lower-case names such as `ms-gf-…`), its address, when and how it was saved, its size and sha256.
- `account/tables/`: the six tables the account names (insider forms and trading plans, Super Micro’s sales by country, a complaint’s figures against the forms, Cantor Fitzgerald’s holdings).
- `build/build.py` also writes the account’s pages from these files: `account/index.html` and `account/facts.html` (Part 0), `account/whole/` and `account/supplement/` (a page for each part, and the facts split into pages by the first part of the fact number).

## How the slides were made

They were drafted with AI models from that account, which is tied to saved copies of public documents and press reports. They may be corrected; this repository’s history will show each correction. To report a fault, open an issue here.

## What is here

- `index.html` and `m/index.html`: the two pages. Each holds the 14 slides as live pages, its stylesheet and its script.
- `slides/`: the 14 slides as pictures, each in a wide and a narrow drawing (shown where scripts are off).
- `account/`: the account (Part 0, the whole account and its supplement), its facts, saved copies and tables, and its pages, as above.
- `src/`, `build/`, `data/`, `REPRODUCE.md`: the slides’ source pages, the scripts that build and check the site, and the tables of sources, as above.
- `assets/fonts/`: the typeface files.

## Licence

Slides, text and tables: CC BY 4.0. The pages’ stylesheet and script and the scripts under `build/`: MIT. See `LICENSE.md`, which also says what is not ours to license.
