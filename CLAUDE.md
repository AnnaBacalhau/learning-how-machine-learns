# Learning how machine learns

Interactive web guide, in English, that explains machine learning to non-specialist adults.
Author: Anna Paula Bacalhau. She talks with Claude in French; the page, the code and the documents are in English.

## Status
- Cover (`index.html`) and one page per chapter, since 2026-12-27.
- Chapter 1 (linear regression): complete, in `linear-regression.html`.
- Chapter 2 (polynomial regression): complete, in `polynomial-regression.html`.
- Chapter 3 (logistic regression): complete, in `logistic-regression.html`.
- Chapters 4 to 8: "Coming soon" pages (title, question, what the chapter will cover).
- Still to do: the beginner test of chapters 1 to 3.

## Private files (ignored by git, never commit them)
- `docs/decisions.md`: all design decisions. Read it before changing the format or writing a chapter.
- `.claude/methods.md`: log of the process and of every decision with its reason, for a future article. Add a dated entry after each important step.

This repository is meant to be **public** on GitHub (`learning-how-machine-learns`): nothing personal in tracked files.

## Structure
- `index.html`: the cover (title, tagline, animation, one card per chapter, how a chapter works).
- One page per chapter, named after the method: `linear-regression.html`, `polynomial-regression.html`, `logistic-regression.html`, `regression-tree.html`, `k-means.html`, `pca.html`, `t-sne.html`, `neural-network.html`.
- `common.css`: styles shared by every page, including the chapter building blocks (sliders, charts, code box, challenge).
- `common.js`: the chapter list `CH`, the chapter menu, the simulated city (`rnd`, `U`, `Z`, `makeDays`), `descend` (gradient descent for a line), `plot` (SVG charts: a line or a curve, hidden points, the true rule), `nice` and `tip`, `linkSettings` (sliders linked to lines of the Python code) and `startPython` (Pyodide in a Web Worker, stopped after 10 s).
- Each page keeps its own script and the few styles that only it uses. Plain HTML, CSS and JavaScript: no build step, no server.
- The top bar and the footer are written in each page (no JavaScript needed to read them); the menu is filled by `common.js`.

## Adding or finishing a chapter
1. Write the chapter in its page, following the path of chapter 1 (method, problem, data, code with "What do you expect?", limits, challenge).
2. In `common.js`, set the chapter to ready (`true`) in `CH`, and write its tests in `tests/test_page.py` (the tests read `CH` to know which chapters are ready).
3. Run `.venv/bin/python tools/chapters.py` (`tools/publish.py` runs it first anyway). From `CH`, it rewrites the cover's cards, the "Next chapter · coming soon" links and the guide's note on the website (`data-guide-status`, in French and English). Never change those by hand.
4. If two chapters need the same code, move it into `common.js` then, not before (this is how `linkSettings` and `startPython` got there, with chapter 2).

## Rules
- Fixed colour roles: blue = data, solid ink line = model, magenta = error. Yellow = the guide itself.
- Check the light theme, the dark theme and a 390 px width. No horizontal scrolling of the page.
- Simple English, short sentences. Equations go in "The math" box.
- Simulated data: always say so on the page.
- scikit-learn must only load in the first chapter that uses it.
- Fonts are hosted in `fonts/` (SIL Open Font License): nothing is requested from Google.

## How the code works (chapter 1)
- `P` holds the settings; the `[data-ctl]` sliders write them into the Python code with `setIn`, and `readIn` reads them back.
- `makeDays` (JS, in `common.js`) and `make_days` (Python, in `BOOT`) use the same random draws `U` and `Z`. Changing one means changing the other.
- `learn` uses `descend` (in `common.js`), a JS copy of the Python calculation: instant drawing, and a fallback if Python does not load. It must stay identical to the code in `template`. The cover's animation uses the same `descend`.
- `rnd` is a seeded generator: chapter 1 draws its summer days after `U` and `Z`. Do not call `rnd` elsewhere before that, or those days change.
- Python runs through `startPython` (common.js). Each page gives its own `BOOT`: the data functions and `_run`, which checks the reader's code and returns JSON for the charts.
- The reader's code must define `temperature`, `demand`, `x` and `history`.

## How the code works (chapter 2)
- Same structure as chapter 1: `P`, `CTL`, `template`, `linkSettings`, a page copy of the calculation (`model`) and Python.
- The year: `rule` (chapter 1's rule extended to summer), `makeYear` (days 0 to n−1 of `U`, `Z`, at most 150) and `hiddenDays` (days 150 to 199, always the same 50). Same functions in Python: `make_year`, `hidden_days`.
- Fitting: `np.polyfit` in Python; in the page, `polyfit`, a least-squares solver (Householder QR, columns scaled as NumPy does). The degree is capped at `n_days − 1`.
- The reader's code must define `temperature`, `demand`, `hidden_t`, `hidden_d`, `predict` (a function) and `errors` (seen and hidden error for each degree). `_run` evaluates `predict` on a grid from −15 to 45 °C, and the page draws that grid.
- Challenge: step 1 with 20 days, within 5% of the best hidden error; step 2 with 150 days and degree 15, within 15%. Values checked with NumPy on the page's random draws (noise 8): best degree 7 with 20 days (86.3); degree 15 with 150 days gives 65.8 for a best of 60.2.

## How the code works (chapter 3)
- The messages: `MSG`, 300 messages `[money words per 100, capitals %, 1 if spam]`, drawn with `rnd` right after `U` and `Z` (so the page must not call `rnd` before). 0 to 199 are the old messages (learning), 200 to 299 the new ones (counting mistakes). Python receives the same list (`_msg`) through `old_messages` and `new_messages`: the data are never drawn twice.
- Learning: gradient descent on the log loss, written in NumPy (`learning_rate = 0.5`, not a slider). The page copy is `learn`. scikit-learn is only shown, in "The short way", never loaded.
- The reader's code must define `threshold`, `new_words`, `new_capitals`, `new_spam` and `spam_probability(w, c)` (a function). `_run` evaluates it on the new messages and on a 57 × 41 grid of clues; the page draws the boundary from that grid (marching squares), so it stays right even if the reader changes the model.
- Mistakes are always counted by the page (`count`), from the probabilities and the threshold.
- Challenge: step 1, no real message lost; step 2, among the thresholds 0.05 to 0.95 that lose none, the fewest spams in the inbox. Only with at least 100 steps. Values (300 steps): 4 lost and 7 in the inbox at 0.5; 0 lost and 11 in the inbox at 0.8, the answer.

## Test
Playwright runs in a virtual environment of the project:

    python3 -m venv .venv
    .venv/bin/pip install playwright
    .venv/bin/playwright install chromium
    .venv/bin/python tests/test_page.py

The tests check every page: the cover, chapters 1 to 3 with the real Python (the page and Python must show the same numbers), and each "Coming soon" page (menu, internal links, no horizontal overflow at 1280 and 390 px in light and dark themes, no JavaScript error).

## Publish
Address: https://apbacalhau.com/learning-how-machine-learns/ (neighbouring repository `../apbacalhau-site`, read its README). A `git push` on `main` of that repository publishes automatically on Hostinger.
1. Run `.venv/bin/python tools/publish.py`: it brings the pages in line with `CH` (`tools/chapters.py`), runs the tests, then copies exactly the published files (HTML pages, `common.css`, `common.js`, `fonts/`) into `../apbacalhau-site/learning-how-machine-learns/`, and removes files that no longer exist here. `--dry-run` only shows what would change. Never edit the copy in the site by hand.
2. The guide's card on the site (`index.html`, `en/index.html`): its note on the number of chapters is written by `tools/chapters.py`; change the rest of the card by hand.
3. Python comes from jsDelivr: the site's legal notice says so, in the project's paragraph. If the guide loads anything else from outside, complete that paragraph, in French and in English.
4. Ask Anna Paula before every `git push`.
