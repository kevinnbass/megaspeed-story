# Check and rebuild this site

Three things can be checked from this repository. None needs an account or a key.

## 1. Trace a sentence to the page it rests on (no tools needed)

1. Find the sentence in `data/sentences.tsv` (column `sentence`; `slide` and `where` say where it is printed).
2. `account_passage` is the passage of the account the sentence was written from. `facts` lists the numbers of the facts behind it.
3. Look each number up in `data/sources.tsv` (column `fact_id`). `page_words` are the words of the page the fact rests on,
   `address` is the page, `basis` says whether it is a document, a named statement or a press report.
4. Open the address and find the words. If the page has changed or gone, look for a capture of the address at web.archive.org
   near the time in `copy_saved_utc`; `copy_sha256` is the fingerprint of the copy that was read.

`data/README.md` explains every column.

## 2. Build the two pages again (Python 3.9 or later, nothing to install)

    git clone https://github.com/kevinnbass/megaspeed-story
    cd megaspeed-story
    python3 build/build.py
    git status --short

The last command prints nothing: the builder wrote `index.html`, `m/index.html`, `README.md` and `LICENSE.md` again, byte for byte,
from the slide pages under `src/slides/`, the slides' words in `src/deck.json` and the row counts of the tables under `data/`.

To see one slide alone, serve the folder (`python3 -m http.server`) and open `src/slides/03.desktop.html` there; opened straight
from the disk a browser will not load the typeface files. To change a slide, edit its two pages under `src/slides/` (and its
words in `src/deck.json`, which the builder tests against the page), then build.

The typeface files under `assets/fonts/` are cut from Inter 4.1 (https://github.com/rsms/inter/releases) to the characters the
pages use. To cut them again: `pip install fonttools brotli`, then `python3 build/build.py --fonts <the folder with Inter's .otf
files>`. They were cut with fontTools 4.61.1; another version may write other bytes for the same letters.

## 3. Compare the live slides with their source pages (needs a browser driver)

    pip install playwright pillow
    playwright install chromium
    python3 build/check.py ../megaspeed-check all

About five minutes. It serves the folder locally, opens both pages, and writes `report_all.json` and pictures into the folder
named. The report says, for each of the 28 drawings, whether the live slide has the same elements and words as its source page
and how far any element moved; whether the keys, buttons and contents sheet land on the right slide; whether every part of the
narrow page enters; and how the page stands without scripts, with reduced motion and on paper. The pictures show five moments of
six slides' entrances.

`python3 build/render.py` draws the 28 pictures under `slides/` again (what a browser without scripts is shown). Another
machine's browser may write other bytes for the same picture.

## What cannot be rebuilt from here

- **The saved copies of the pages.** News reports belong to their publishers, so `data/sources.tsv` gives each page's address,
  the words relied on, and the fingerprint and time of the copy that was read.
- **The account as a whole.** `data/sentences.tsv` quotes the passage of the account behind each sentence; the full account is
  not yet published.
- **The drafting.** The slides were drafted with AI models from the account, and that step is not a script that can be run
  again. What can be checked is its result: every sentence against its passage and its pages, as in 1.
