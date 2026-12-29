# Learning how machine learns

An interactive guide to machine learning for curious adults. Move the sliders or edit real Python code, right in the browser, and watch a model learn.

**Online:** https://apbacalhau.com/learning-how-machine-learns/

## What it is
Eight chapters, each built around one simple method that is still useful today, and a single new idea:

1. Linear regression: electricity demand on cold days (**available**)
2. Polynomial regression: the same city over a whole year, and overfitting (**available**)
3. Logistic regression: spam filtering, boundaries and thresholds (**available**)
4. Regression tree: demand for shared bikes
5. K-means: redrawing a photo with a few colours
6. PCA: handwritten digits summed up on two axes
7. t-SNE: the same digits, and how such a map can mislead
8. A small neural network: recognising the digits

Each chapter follows the same path: the method and its uses, the problem, the data, the code with its sliders (after a "What do you expect?" question), the limits, and a challenge.

## How it works
- Plain HTML, CSS and JavaScript: no framework, no build step, no server.
- The Python code shown on the page really runs, in the browser, with [Pyodide](https://pyodide.org) and NumPy, inside a Web Worker that is stopped after 10 seconds.
- The page also keeps a JavaScript copy of each calculation, so the charts react instantly to the sliders and still work if Python cannot load.
- Python and the page use the same random draws, so both always show the same simulated data.
- No cookies, no tracking. Fonts are hosted with the page; only Pyodide is loaded from jsDelivr.

## Structure
```
index.html                 the cover: all eight chapters
linear-regression.html     chapter 1 (one page per chapter, named after the method)
polynomial-regression.html chapter 2
logistic-regression.html   chapter 3
regression-tree.html       chapter 4
k-means.html … neural-network.html   chapters 5 to 8, coming soon
common.css, common.js      styles and code shared by every page
data/                      real data, rebuilt by tools/make_spambase.py (chapter 3) and tools/make_bikes.py (chapter 4)
fonts/                     hosted fonts (SIL Open Font License)
tests/                     browser tests with Playwright and the real Pyodide
tools/publish.py           copies the guide into the website repository, after the tests
```

## Run it
Open `index.html` in a browser. An internet connection is needed to load Pyodide.

## Test it
```
python3 -m venv .venv
.venv/bin/pip install playwright
.venv/bin/playwright install chromium
.venv/bin/python tests/test_page.py
```

## Publish it
The website is a separate repository (`apbacalhau-site`). `.venv/bin/python tools/publish.py` first brings every page in line with the chapter list in `common.js` (`tools/chapters.py`: cover cards, "Next chapter" links, the website's note), runs the tests, then copies the published files into it; the website is then committed and pushed from there.

## Status
Chapters 1 to 4 are online. Chapters 5 to 8 have their page and are coming soon.

## Licence
By Anna Paula Bacalhau, [apbacalhau.com](https://apbacalhau.com). Text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT, see `LICENSE`. Fonts: SIL Open Font License, see `fonts/LICENSES.txt`. Data of chapter 3: Spambase, by Mark Hopkins, Erik Reeber, George Forman and Jaap Suermondt (1999), UCI Machine Learning Repository, https://doi.org/10.24432/C53G6X, CC BY 4.0; we only shuffled the rows. Data of chapter 4: Bike Sharing Dataset, by Hadi Fanaee-T (2013), from Capital Bikeshare, UCI Machine Learning Repository, https://doi.org/10.24432/C5W894, CC BY 4.0 (Fanaee-T and Gama, Progress in Artificial Intelligence, 2013, https://doi.org/10.1007/s13748-013-0040-3); we kept 6 columns, turned the temperature back into °C and shuffled the rows.
