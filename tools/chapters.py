"""Bring every page in line with the chapter list CH in common.js, the single place that says which chapters are ready.

When a chapter becomes ready, set it to true in CH, then run this script (tools/publish.py runs it first). It rewrites:
  - the cover's chapter cards (index.html): "Read the chapter" or "Coming soon";
  - the "Next chapter" links at the end of each chapter: with or without "coming soon";
  - the guide's note on the website (apbacalhau-site, index.html and en/index.html): how many chapters are online.
The tests also read CH, so they know which pages to test as chapters.

Usage, from this repository:
    .venv/bin/python tools/chapters.py            update the files
    .venv/bin/python tools/chapters.py --check    only say which files are out of date
"""
import argparse
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "apbacalhau-site"
WORDS_EN = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight"]
WORDS_FR = ["aucun", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit"]


def read_chapters():
    """[(slug, title, blurb, ready)] from CH in common.js."""
    js = (ROOT / "common.js").read_text(encoding="utf-8")
    found = re.findall(r"\['([a-z-]+)', '([^']+)', '([^']+)', (true|false)\]", js)
    if len(found) != 8:
        sys.exit(f"Expected 8 chapters in CH (common.js), found {len(found)}.")
    return [(slug, title, blurb, ready == "true") for slug, title, blurb, ready in found]


def cover(text, chapters):
    """The cards of the cover, one <li> per chapter, inside <ol class="chapters">."""
    cards = []
    for i, (slug, title, blurb, ready) in enumerate(chapters, 1):
        end = '<span class="go">Read the chapter →</span>' if ready else '<span class="soon">Coming soon</span>'
        cards.append(f'    <li><a href="{slug}.html"{" class=ready" if ready else ""}><small>Chapter {i}</small>'
                     f'<b>{html.escape(title)}</b><p>{html.escape(blurb)}</p>{end}</a></li>')
    new, n = re.subn(r'(<ol class="chapters">\n).*?(\n  </ol>)', lambda m: m[1] + "\n".join(cards) + m[2], text, flags=re.S)
    if n != 1:
        sys.exit('index.html: could not find <ol class="chapters">.')
    return new


def next_links(text, ready):
    """At the end of a chapter: "Next chapter", followed by " · coming soon" if that chapter is not ready."""
    return re.sub(r'(<a href="([a-z-]+)\.html"><small>Next chapter)(?: · coming soon)?(</small>)',
                  lambda m: m[1] + ("" if ready.get(m[2], True) else " · coming soon") + m[3], text)


def site_note(lang, n):
    """The sentence under the guide's card on the website."""
    if lang == "fr":
        if n == 8:
            return "En anglais. Les huit chapitres sont en ligne."
        rest = "l'autre est en préparation" if n == 7 else f"les {WORDS_FR[8 - n]} autres sont en préparation"
        head = "Un chapitre sur huit est en ligne" if n == 1 else f"{WORDS_FR[n].capitalize()} chapitres sur huit sont en ligne"
        return f"En anglais. {head} ; {rest}."
    if n == 8:
        return "All eight chapters are online."
    rest = "the other one is on the way" if n == 7 else f"the other {WORDS_EN[8 - n]} are on the way"
    return f"{WORDS_EN[n].capitalize()} of the eight chapters {'is' if n == 1 else 'are'} online; {rest}."


def site(text, lang, n, name):
    """The note marked data-guide-status in the website's home page."""
    new, k = re.subn(r'(<p class="note" data-guide-status>)[^<]*(</p>)', lambda m: m[1] + site_note(lang, n) + m[2], text)
    if k != 1:
        sys.exit(f'{name}: could not find <p class="note" data-guide-status>.')
    return new


def sync(write=True):
    """Bring the files in line with CH. Returns the files that changed (or would change)."""
    chapters = read_chapters()
    ready = {slug: r for slug, _, _, r in chapters}
    n = sum(ready.values())
    jobs = [(ROOT / "index.html", lambda t: cover(t, chapters))]
    jobs += [(ROOT / f"{slug}.html", lambda t: next_links(t, ready)) for slug in ready]
    if (SITE / ".git").exists():
        jobs += [(SITE / "index.html", lambda t: site(t, "fr", n, "apbacalhau-site/index.html")),
                 (SITE / "en" / "index.html", lambda t: site(t, "en", n, "apbacalhau-site/en/index.html"))]
    changed = []
    for path, change in jobs:
        old = path.read_text(encoding="utf-8")
        new = change(old)
        if new != old:
            changed.append(path)
            if write:
                path.write_text(new, encoding="utf-8")
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="only say which files are out of date")
    args = parser.parse_args()
    changed = sync(write=not args.check)
    for path in changed:
        print(f"  {'out of date' if args.check else 'updated':12} {path.relative_to(ROOT.parent)}")
    if not changed:
        print("Every page already matches the chapter list.")
    sys.exit(1 if args.check and changed else 0)


if __name__ == "__main__":
    main()
