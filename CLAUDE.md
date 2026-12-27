# Learning how machine learns

Interactive web guide, in English, that explains machine learning to non-specialist adults.
Author: Anna Paula Bacalhau. She talks with Claude in French; the page, the code and the documents are in English.

## Status
- Cover (`index.html`) and one page per chapter, since 2026-12-27.
- Chapter 1 (linear regression): complete, in `linear-regression.html`.
- Chapters 2 to 8: "Coming soon" pages (title, question, what the chapter will cover).
- Next: have chapter 1 tested by a real beginner, then write chapter 2.

## Private files (ignored by git, never commit them)
- `docs/decisions.md`: all design decisions. Read it before changing the format or writing a chapter.
- `.claude/methods.md`: log of the process and of every decision with its reason, for a future article. Add a dated entry after each important step.

This repository is meant to be **public** on GitHub (`learning-how-machine-learns`): nothing personal in tracked files.

## Structure
- `index.html`: the cover (title, tagline, animation, one card per chapter, how a chapter works).
- One page per chapter, named after the method: `linear-regression.html`, `polynomial-regression.html`, `logistic-regression.html`, `regression-tree.html`, `k-means.html`, `pca.html`, `t-sne.html`, `neural-network.html`.
- `common.css`: styles shared by every page, including the chapter building blocks (sliders, charts, code box, challenge).
- `common.js`: the chapter list `CH`, the chapter menu, the simulated city (`rnd`, `U`, `Z`, `makeDays`), `descend` (gradient descent for a line) and `plot` (SVG charts).
- Each page keeps its own script and the few styles that only it uses. Plain HTML, CSS and JavaScript: no build step, no server.
- The top bar and the footer are written in each page (no JavaScript needed to read them); the menu is filled by `common.js`.

## Adding or finishing a chapter
1. Write the chapter in its page, following the path of chapter 1 (method, problem, data, code with "What do you expect?", limits, challenge).
2. In `common.js`, set the chapter to ready (`true`) in `CH`; in `tests/test_page.py`, add it to `READY` and write its tests.
3. On the cover, turn its card into a ready card ("Read the chapter").
4. If two chapters need the same code (for example the Python worker), move it into `common.js` then, not before.

## Rules
- Fixed colour roles: blue = data, solid ink line = model, magenta = error. Yellow = the guide itself.
- Check the light theme, the dark theme and a 390 px width. No horizontal scrolling of the page.
- Simple English, short sentences. Equations go in "The math" box.
- Simulated data: always say so on the page.

## How the code works (chapter 1)
- `P` holds the settings; the `[data-ctl]` sliders write them into the Python code with `setIn`, and `readIn` reads them back.
- `makeDays` (JS, in `common.js`) and `make_days` (Python, in `BOOT`) use the same random draws `U` and `Z`. Changing one means changing the other.
- `learn` uses `descend` (in `common.js`), a JS copy of the Python calculation: instant drawing, and a fallback if Python does not load. It must stay identical to the code in `template`. The cover's animation uses the same `descend`.
- `rnd` is a seeded generator: chapter 1 draws its summer days after `U` and `Z`. Do not call `rnd` elsewhere before that, or those days change.
- Python runs in a Web Worker (Pyodide 0.27.7 and NumPy, from jsDelivr), stopped after 10 s.
- The reader's code must define `temperature`, `demand`, `x` and `history`.
- scikit-learn must only load in the first chapter that uses it.
- Fonts are hosted in `fonts/` (SIL Open Font License): nothing is requested from Google.

## Test
Playwright runs in a virtual environment of the project:

    python3 -m venv .venv
    .venv/bin/pip install playwright
    .venv/bin/playwright install chromium
    .venv/bin/python tests/test_page.py

The tests check every page: the cover, chapter 1 with the real Python, and each "Coming soon" page (menu, internal links, no horizontal overflow at 1280 and 390 px in light and dark themes, no JavaScript error).

## Publish
Address: https://apbacalhau.com/learning-how-machine-learns/ (neighbouring repository `../apbacalhau-site`, read its README). A `git push` on `main` of that repository publishes automatically on Hostinger.
1. Run `.venv/bin/python tools/publish.py`: it runs the tests, then copies exactly the published files (HTML pages, `common.css`, `common.js`, `fonts/`) into `../apbacalhau-site/learning-how-machine-learns/`, and removes files that no longer exist here. `--dry-run` only shows what would change. Never edit the copy in the site by hand.
2. The project cards are in `index.html` and `en/index.html` of the site: update them when a chapter is added.
3. Python comes from jsDelivr: the site's legal notice says so, in the project's paragraph. If the guide loads anything else from outside, complete that paragraph, in French and in English.
4. Ask Anna Paula before every `git push`.
