# Learning how machine learns

Interactive web guide, in English, that explains machine learning to non-specialist adults.
Author: Anna Paula Bacalhau. She talks with Claude in French; the page, the code and the documents are in English.

## Status
- Cover (`index.html`) and one page per chapter, since 2026-12-27.
- Chapter 1 (linear regression): complete, in `linear-regression.html`.
- Chapter 2 (polynomial regression): complete, in `polynomial-regression.html`.
- Chapter 3 (logistic regression): complete, in `logistic-regression.html`.
- Chapter 4 (regression tree): complete, in `regression-tree.html`.
- Chapters 5 to 8: "Coming soon" pages (title, question, what the chapter will cover).
- Still to do: the beginner test of chapters 1 to 4.

## Private files (ignored by git, never commit them)
- `docs/decisions.md`: all design decisions. Read it before changing the format or writing a chapter.
- `.claude/methods.md`: log of the process and of every decision with its reason, for a future article. Add a dated entry after each important step.

This repository is meant to be **public** on GitHub (`learning-how-machine-learns`): nothing personal in tracked files.

## Structure
- `index.html`: the cover (title, tagline, animation, one card per chapter, how a chapter works).
- One page per chapter, named after the method: `linear-regression.html`, `polynomial-regression.html`, `logistic-regression.html`, `regression-tree.html`, `k-means.html`, `pca.html`, `t-sne.html`, `neural-network.html`.
- `common.css`: styles shared by every page, including the chapter building blocks (sliders, charts, code box, challenge).
- `common.js`: the chapter list `CH`, the chapter menu, the simulated city (`rnd`, `U`, `Z`, `makeDays`), `descend` (gradient descent for a line), `plot` (SVG charts: a line or a curve, hidden points, the true rule; axis titles `xl`, `yl`), `nice` and `tip`, `linkSettings` (sliders linked to lines of the Python code) and `startPython` (Pyodide in a Web Worker, stopped after 10 s).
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
- Data: simulated in chapters 1 and 2 (always say so on the page), real from chapter 3 on (credit the source and its licence on the page and in the footer; keep a script in `tools/` that rebuilds the file from the official source).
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
- Real data: Spambase (UCI, CC BY 4.0, credited on the page and in its footer). `data/spambase.json` is built by `tools/make_spambase.py` from the official files: rows shuffled once (NumPy, seed 2027), values unchanged. Rows 0 to 999 are the new e-mails (counting mistakes), 1000 to 4600 the old ones (learning). Columns 51 and 55 are the two clues of step 1 ("!" and the longest run of capitals), 57 is the answer.
- The page loads the JSON with `fetch`, then sends the same rows to Python (`_rows`) through `old_messages(chosen)` and `new_messages(chosen)`: the data are never read twice.
- Settings: `threshold` (0.01 to 0.99), `n_steps`, and `chosen`, the list of clues by short name (`"free"`, `"!"`, `"capitals_longest"`…) or `"all"`. The checkboxes (14 telling clues and "All 57") read and write the `chosen` line with `readChosen` and `setChosen`; `linkSettings` only handles the two sliders. Clues are squashed with log10(1 + c), then rescaled. Learning: gradient descent on the log loss in NumPy (`learning_rate = 0.5`, not a slider); the page copy is `learn`. scikit-learn is only shown, in "The short way", never loaded.
- The reader's code must define `threshold`, `new_clues`, `new_spam` and `spam_probability(c)` (a function of a table of clues). With exactly 2 clues, `_run` also evaluates it on a 57 × 41 grid of the map (squashed axes), and the page draws the boundary from it (marching squares). Each clue has its own axis (`LO`, `HI`, `TK`, from its smallest value to a round value above 99% of the e-mails; "!" and the capitals keep the axes of step 1), sent to Python at start so that both build the same grid. With 1 or 3 and more clues there is no map.
- Mistakes are always counted by the page (`count`). The limits section uses its own two-clue page model (`R2`).
- Challenge: lose at most 6 of the 621 real messages (`CAREFUL`) and catch the most spams among thresholds 0.01 to 0.99; step 1 with "!" and the capitals (answer 0.86, 31% caught), step 2 with all 57 (0.99, 45%); the challenge has a button for each. At 0.5 with 2 clues: 68 lost, 119 spams in the inbox.

## How the code works (chapter 4)
- Real data: Bike Sharing Dataset (UCI, CC BY 4.0, credited on the page and in its footer; the dataset asks to cite Fanaee-T and Gama, 2013). `data/bikes.json` is built by `tools/make_bikes.py` from the official `day.csv`: 6 columns (date, temperature in °C rounded to 0.1, year, weather 1 to 3, working day, bikes), rows shuffled once (NumPy, seed 2027). Rows 0 to 182 are the hidden days, 183 to 730 the days it learns from.
- Settings: `max_depth` (1 to 15) and `n_clues` (2: temperature and year; 4: + weather and working day). The code accepts 1 or 3 too (the "Going further" box uses 1).
- The reader's code grows the tree once, 15 levels deep, with plain NumPy loops (`best_question`, `grow`); `predict(c, depth)` stops after `depth` questions. A node is `(average, days)` for a leaf, or `(average, days, clue, cut, yes, no)`; "yes" means clue < cut, and cuts are values seen in the data. scikit-learn is only shown, in "The short way".
- The page copy (`grow`, `walk`) must pick exactly the same questions as NumPy, so it adds numbers the way NumPy does (`psum`, pairwise summation in blocks of 8). With ordinary sums, two almost equal questions could swap. All 30 settings were checked identical.
- The reader's code must define `max_depth`, `clues`, `bikes`, `hidden_clues`, `hidden_bikes`, `predict` and `errors`; `tree` is optional (without it, no diagram). `_run` evaluates `predict` on the staircase grid (`GRID`, halfway between 0.1 °C steps) when there are 1 or 2 clues.
- The error shown is the average absolute gap in bikes; the tree itself chooses questions with squared gaps.
- Challenge: the smallest average gap on the hidden days; step 1 with 2 clues (depth 3, 670 bikes), step 2 with 4 (depth 6, 628). At depth 2 with 2 clues: 887 and 766. Temperature alone gives a best depth of 1, which is why step 1 uses the year too.

## Test
Playwright runs in a virtual environment of the project:

    python3 -m venv .venv
    .venv/bin/pip install playwright
    .venv/bin/playwright install chromium
    .venv/bin/python tests/test_page.py

The tests check every page: the cover, chapters 1 to 4 with the real Python (the page and Python must show the same numbers), and each "Coming soon" page (menu, internal links, no horizontal overflow at 1280 and 390 px in light and dark themes, no JavaScript error).

## Publish
Address: https://apbacalhau.com/learning-how-machine-learns/ (neighbouring repository `../apbacalhau-site`, read its README). A `git push` on `main` of that repository publishes automatically on Hostinger.
1. Run `.venv/bin/python tools/publish.py`: it brings the pages in line with `CH` (`tools/chapters.py`), runs the tests, then copies exactly the published files (HTML pages, `common.css`, `common.js`, `fonts/`, `data/`) into `../apbacalhau-site/learning-how-machine-learns/`, and removes files that no longer exist here. `--dry-run` only shows what would change. Never edit the copy in the site by hand.
2. The guide's card on the site (`index.html`, `en/index.html`): its note on the number of chapters is written by `tools/chapters.py`; change the rest of the card by hand.
3. Python comes from jsDelivr: the site's legal notice says so, in the project's paragraph. If the guide loads anything else from outside, complete that paragraph, in French and in English.
4. Ask Anna Paula before every `git push`.
