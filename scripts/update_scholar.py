"""Update the citation numbers in publications.html.

Citations and h-index come from Google Scholar, journal citation rates from OpenAlex.
Run by .github/workflows/scholar.yml every week, or by hand:
python3 scripts/update_scholar.py

If Scholar cannot be read, the script stops with an error and the page keeps its last numbers.
A single paper or journal that is not found keeps its last number, with a warning.
"""

import datetime
import html
import json
import pathlib
import re
import sys
import urllib.request

PROFILE = "https://scholar.google.com/citations?user=0m8Rc3oAAAAJ&hl=en&pagesize=100"
JOURNAL = "https://api.openalex.org/sources/issn:"
PAGE = pathlib.Path(__file__).resolve().parent.parent / "publications.html"


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def warn(message):
    print(f"::warning::{message}")  # shown as a warning on GitHub


def letters(text):
    """Only letters and digits, so that punctuation does not matter when comparing titles."""
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return re.sub(r"[\W_]+", "", text).lower()


def read_scholar():
    profile = download(PROFILE)
    totals = {}
    for label in ("Citations", "h-index"):
        # First value in the row: all time, not the last five years
        match = re.search(rf'>{label}</a></td><td class="gsc_rsb_std">(\d+)</td>', profile)
        if not match or int(match[1]) == 0:
            sys.exit(f"No {label} found on Google Scholar (blocked, or the page changed)")
        totals[label] = match[1]

    papers = {}
    for row in re.findall(r'<tr class="gsc_a_tr">.*?</tr>', profile, re.S):
        title = re.search(r'class="gsc_a_at">(.*?)</a>', row, re.S)
        cited = re.search(r'class="gsc_a_ac[^"]*">(\d*)</a>', row)
        if title and cited:
            papers[letters(title[1])] = cited[1] or "0"
    if not papers:
        sys.exit("No papers found on Google Scholar (the page changed)")
    return totals, papers


def fill(text, attribute, value):
    text, count = re.subn(
        rf"(<span {attribute}>)[^<]*(</span>)", rf"\g<1>{value}\g<2>", text
    )
    if count != 1:
        sys.exit(f"Expected one <span {attribute}>, found {count}")
    return text


def update_entry(entry, papers):
    """Fill in the numbers of one paper (one <li>)."""
    if 'class="cited"' in entry:
        found = [title for title in papers if title and title in letters(entry)]
        if found:
            entry = fill(entry, 'class="cited"', papers[max(found, key=len)])
        else:
            warn(f"Not found on Google Scholar: {re.sub('<[^>]+>', '', entry).strip()[:120]}")

    journal = re.search(r'class="rate" data-issn="([^"]+)"', entry)
    if journal:
        try:
            stats = json.loads(download(JOURNAL + journal[1]))["summary_stats"]
            entry = fill(entry, journal[0], f'{stats["2yr_mean_citedness"]:.1f}')
        except (OSError, ValueError, KeyError, TypeError) as error:
            warn(f"No OpenAlex number for journal {journal[1]}: {error}")
    return entry


def main():
    totals, papers = read_scholar()
    page = PAGE.read_text(encoding="utf-8")
    page = fill(page, 'id="citations"', totals["Citations"])
    page = fill(page, 'id="h-index"', totals["h-index"])
    page = fill(page, 'id="scholar-date"', datetime.date.today().strftime("%B %Y"))
    page = re.sub(r"<li>.*?</li>", lambda li: update_entry(li[0], papers), page, flags=re.S)
    PAGE.write_text(page, encoding="utf-8")
    print(f'{totals["Citations"]} citations, h-index {totals["h-index"]}')


if __name__ == "__main__":
    main()
