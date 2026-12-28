"""Copy the guide into the website repository, after the tests pass.

The website (apbacalhau.com) is the neighbouring repository ../apbacalhau-site.
The guide lives there in learning-how-machine-learns/, as a copy of the files below.
Never edit that copy by hand: change the guide here, then run this script.

Usage, from this repository:
    .venv/bin/python tools/publish.py              run the tests, then copy
    .venv/bin/python tools/publish.py --dry-run    only show what would change
    .venv/bin/python tools/publish.py --skip-tests copy without running the tests

First, tools/chapters.py brings every page in line with CH in common.js.
The script does not commit or push: read `git status` in the site repository, then commit and push there.
"""
import argparse
import filecmp
import shutil
import subprocess
import sys
from pathlib import Path

import chapters  # tools/chapters.py: brings the pages in line with CH in common.js

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "apbacalhau-site"
TARGET = SITE / "learning-how-machine-learns"

# What the website needs, and nothing else. Private notes, tests and documents never leave this repository.
PUBLISHED = ["*.html", "common.css", "common.js", "fonts/*", "data/*"]


def published_files():
    """Paths relative to ROOT of every file that belongs on the website."""
    files = set()
    for pattern in PUBLISHED:
        files.update(p.relative_to(ROOT) for p in ROOT.glob(pattern) if p.is_file())
    return sorted(files)


def plan(files):
    """Compare the guide with the copy on the website: what to add, update and remove."""
    added, updated = [], []
    for rel in files:
        dest = TARGET / rel
        if not dest.exists():
            added.append(rel)
        elif not filecmp.cmp(ROOT / rel, dest, shallow=False):
            updated.append(rel)
    wanted = {str(rel) for rel in files}
    removed = sorted(p.relative_to(TARGET) for p in TARGET.rglob("*")
                     if p.is_file() and str(p.relative_to(TARGET)) not in wanted) if TARGET.exists() else []
    return added, updated, removed


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--dry-run", action="store_true", help="only show what would change")
    parser.add_argument("--skip-tests", action="store_true", help="copy without running the tests")
    args = parser.parse_args()

    if not (SITE / ".git").exists():
        sys.exit(f"Website repository not found: {SITE}")

    # Every page must match the chapter list CH in common.js (cover cards, "Next chapter" links, the website's note).
    changed = chapters.sync(write=not args.dry_run)
    for path in changed:
        print(f"  {'would update' if args.dry_run else 'updated':12} {path.relative_to(ROOT.parent)} (from CH in common.js)")
    if changed and not args.dry_run:
        print("Commit these changes in learning-ML too.")

    if not args.skip_tests and not args.dry_run:
        print("Running the tests (about a minute)...")
        result = subprocess.run([sys.executable, str(ROOT / "tests" / "test_page.py")], capture_output=True, text=True)
        if result.returncode != 0:
            print(result.stdout[-3000:])
            sys.exit("Tests failed: nothing was copied.")
        print("All tests passed.")

    files = published_files()
    added, updated, removed = plan(files)
    if not (added or updated or removed):
        print("The website already has this version of the guide: nothing to copy.")
        return
    for label, items in (("new", added), ("changed", updated), ("removed", removed)):
        for rel in items:
            print(f"  {label:8} learning-how-machine-learns/{rel}")
    if args.dry_run:
        print("Dry run: nothing was copied.")
        return

    for rel in added + updated:
        dest = TARGET / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dest)
    for rel in removed:
        (TARGET / rel).unlink()
    print(f"\nCopied into {TARGET}.")
    print("Next: in apbacalhau-site, check `git status`, then commit and push.")


if __name__ == "__main__":
    main()
