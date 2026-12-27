# Learning how machine learns

Interactive web guide, in English, that explains machine learning to non-specialist adults.
Author: Anna Paula Bacalhau. She talks with Claude in French; the page, the code and the documents are in English.

## Status
- Chapter 1 (linear regression): complete prototype, currently in `index.html`.
- Chapters 2 to 8: announced only (`CH` array in the script).
- Next: split the guide into one page per chapter (see "Planned structure"), then have chapter 1 tested by a real beginner, then write chapter 2.

## Private files (ignored by git, never commit them)
- `docs/decisions.md`: all design decisions. Read it before changing the format or writing a chapter.
- `.claude/methods.md`: log of the process and of every decision with its reason, for a future article. Add a dated entry after each important step.

This repository is meant to be **public** on GitHub (`learning-how-machine-learns`): nothing personal in tracked files.

## Planned structure (decided on 2026-12-27)
- `index.html` becomes a cover: title, tagline, the animation, then one card per chapter.
- One page per chapter, named after the method: `linear-regression.html`, `polynomial-regression.html`, `logistic-regression.html`, `regression-tree.html`, `k-means.html`, `pca.html`, `t-sne.html`, `neural-network.html`.
- Shared `common.css` and `common.js`. Still plain HTML, CSS and JavaScript: no build step, no server.
- Chapters that are not written yet have their page now, with their title and "Coming soon".

## Rules
- Fixed colour roles: blue = data, solid ink line = model, magenta = error. Yellow = the guide itself.
- Check the light theme, the dark theme and a 390 px width. No horizontal scrolling of the page.
- Simple English, short sentences. Equations go in "The math" box.
- Simulated data: always say so on the page.

## How the code works
- `P` holds the settings; the `[data-ctl]` sliders write them into the Python code with `setIn`, and `readIn` reads them back.
- `makeDays` (JS) and `make_days` (Python, in `BOOT`) use the same random draws `U` and `Z`. Changing one means changing the other.
- `learn` is a JS copy of the Python calculation: instant drawing, and a fallback if Python does not load. It must stay identical to the code in `template`.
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

## Publish
Address: https://apbacalhau.com/learning-how-machine-learns/ (neighbouring repository `../apbacalhau-site`, read its README). A `git push` on `main` of that repository publishes automatically on Hostinger.
1. Copy the HTML pages, `common.*` and the `fonts/` folder into `../apbacalhau-site/learning-how-machine-learns/`. Never copy `docs/`, `tests/`, `.claude/` or `CLAUDE.md`.
2. The project cards are in `index.html` and `en/index.html` of the site: update them when a chapter is added.
3. Python comes from jsDelivr: the site's legal notice says so, in the project's paragraph. If the guide loads anything else from outside, complete that paragraph, in French and in English.
4. Ask Anna Paula before every `git push`.
