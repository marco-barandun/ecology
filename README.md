# Marco Barandun, research website

Plain HTML pages and one stylesheet, published at https://marco-barandun.github.io/ecology/. There is nothing to install: open `index.html` in a browser, edit a file, reload.

- Pages: `index.html`, `research.html`, `publications.html`, `about.html`, `404.html`
- Look: `css/style.css`
- Photos: `images/headers/` (top of each page), `images/about/`, `images/research/`; `images/preview.jpg` is shown when someone shares a link
- Fonts and their licences: `fonts/`

The menu and the footer are repeated in every page, so change them in all five.

## Citation numbers

Every Monday, `.github/workflows/scholar.yml` runs `scripts/update_scholar.py`, which updates `publications.html`:

- total citations, h-index and citations per paper, from Google Scholar
- citation rate of each journal, from OpenAlex. This is a free relative of the impact factor, which itself has no free source

If Scholar refuses the request, the run fails and the page keeps its last numbers; `python3 scripts/update_scholar.py` does the same from your own computer.

For a new paper, copy the `<p class="numbers">` line of another one and change the ISSN of the journal (preprints have no journal, so no rate). The paper is found on Scholar by its title.

## Photos

To replace a photo, save the new one under the same name and in the same format (WebP at the top of a page, JPG elsewhere), then check its caption and `alt` text. Photos are cropped to fit. Remove the metadata first, above all the location. Sizes that look sharp and load fast:

- top of a page: 1920 px wide, and also replace the tiny blurred preview (`--tiny`) in the page: a 32 px wide WebP as base64
- single photo in the text: 1200 x 800 px
- photo in a two-column gallery: 800 x 533 px

## Licence

Photos and texts: © 2026 Marco Barandun, all rights reserved. Code: MIT. Fonts: SIL Open Font License. Details in `LICENSE`.
