"""Browser tests for every page of the guide, with the real Python (Pyodide).

Run:  .venv/bin/python tests/test_page.py
PYODIDE_URL lets you use a copy of Pyodide served somewhere other than jsDelivr.
"""
import os
import re
import threading
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CDN = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"

# The chapters, in order: file name without .html, title. Must match CH in common.js.
CHAPTERS = [
    ("linear-regression", "Linear regression"),
    ("polynomial-regression", "Polynomial regression"),
    ("logistic-regression", "Logistic regression"),
    ("regression-tree", "Regression tree"),
    ("k-means", "K-means"),
    ("pca", "PCA"),
    ("t-sne", "t-SNE"),
    ("neural-network", "A small neural network"),
]
# Which chapters are ready: read from CH in common.js, the single source (see tools/chapters.py).
READY = set(re.findall(r"\['([a-z-]+)', '[^']+', '[^']+', true\]", (ROOT / "common.js").read_text(encoding="utf-8")))
PAGES = [""] + [slug + ".html" for slug, _ in CHAPTERS]


class Handler(SimpleHTTPRequestHandler):
    """Serves the folder, and can swap the Pyodide address in the HTML and JavaScript files."""

    def do_GET(self):
        name = self.path.split("?")[0].lstrip("/") or "index.html"
        if not name.endswith((".html", ".js")) or not (ROOT / name).exists():
            return super().do_GET()
        page = (ROOT / name).read_text(encoding="utf-8")
        body = page.replace(CDN, os.environ.get("PYODIDE_URL", CDN)).encode()
        self.send_response(200)
        kind = "text/html" if name.endswith(".html") else "text/javascript"
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


failures = []


def check(name, ok):
    print(("ok      " if ok else "FAILED  ") + name)
    if not ok:
        failures.append(name)


def common_checks(page, url, errors, label):
    """Checks every page must pass: menu, internal links, no overflow, no JavaScript error."""
    items = page.locator("#menulist li")
    check(f"{label}: the menu lists the 8 chapters", items.count() == 8)
    links = page.eval_on_selector_all("a[href]", "as => as.map(a => a.getAttribute('href'))")
    broken = []
    for href in sorted(set(links)):
        if href.startswith(("http", "mailto:", "#")):
            continue
        target = url.rsplit("/", 1)[0] + "/" + href.split("#")[0]
        try:
            ok = urllib.request.urlopen(target).status == 200
        except Exception:
            ok = False
        if not ok:
            broken.append(href)
    check(f"{label}: no broken internal link {broken or ''}", not broken)
    for width in (1280, 390):
        for scheme in ("light", "dark"):
            page.set_viewport_size({"width": width, "height": 850})
            page.emulate_media(color_scheme=scheme)
            page.wait_for_timeout(150)
            extra = page.evaluate("document.documentElement.scrollWidth - innerWidth")
            check(f"{label}: no horizontal overflow ({width} px, {scheme})", extra <= 0)
    page.set_viewport_size({"width": 1280, "height": 850})
    page.emulate_media(color_scheme="light")
    check(f"{label}: no JavaScript error {errors or ''}", not errors)


def test_cover(browser, base):
    page = browser.new_page(viewport={"width": 1280, "height": 850})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(base)
    cards = page.locator(".chapters a")
    check("cover: 8 chapter cards", cards.count() == 8)
    hrefs = [cards.nth(i).get_attribute("href") for i in range(cards.count())]
    check("cover: cards in the right order", hrefs == [slug + ".html" for slug, _ in CHAPTERS])
    soon = page.locator(".chapters .soon").count()
    check("cover: the other chapters marked 'Coming soon'", soon == len(CHAPTERS) - len(READY))
    check("cover: the animation is drawn", page.locator("#heroviz circle").count() > 0)
    check("cover: a link starts chapter 1", page.locator("a.btn.main[href='linear-regression.html']").count() == 1)
    common_checks(page, base, errors, "cover")
    page.close()


def test_soon(browser, base, i, slug, title):
    page = browser.new_page(viewport={"width": 1280, "height": 850})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    url = base + slug + ".html"
    page.goto(url)
    label = f"chapter {i + 1} ({slug})"
    check(f"{label}: title", page.inner_text("h1") == title)
    check(f"{label}: says 'Coming soon'", "Coming soon" in page.text_content("header"))
    current = page.locator("#menulist a[aria-current=page]")
    check(f"{label}: the menu marks this chapter", current.count() == 1 and current.get_attribute("href") == slug + ".html")
    common_checks(page, url, errors, label)
    page.close()


def test_linear_regression(browser, base):
    page = browser.new_page(viewport={"width": 1280, "height": 850})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    url = base + "linear-regression.html"
    page.goto(url)
    text = lambda i: page.inner_text("#" + i)
    page.wait_for_function(
        "/come from|could not/.test(document.getElementById('state').textContent)", timeout=120000)
    check("chapter 1: Python starts", "come from" in text("state"))
    page.wait_for_function("!document.getElementById('out').hidden")
    check("chapter 1: first Python result", "99.7" in text("out"))

    def settings(lr, steps):
        page.evaluate("""([a, b]) => {
          const s = document.querySelectorAll('[data-ctl] input');
          [a, b].forEach((v, i) => { s[i].value = v; s[i].dispatchEvent(new Event('input')) }) }""", [lr, steps])
        before = text("nums")
        page.wait_for_timeout(1200)
        check(f"chapter 1: the page and Python agree (rate {lr}, {steps} steps)", before == text("nums"))

    settings(0.2, 19)
    check("chapter 1: challenge solved", "You did it" in text("won"))
    settings(1.05, 60)
    check("chapter 1: a step that is too large explodes", "exploded" in text("say"))

    page.fill("#code", page.input_value("#code").replace("slope * x", "slop * x", 1))
    page.click("#run")
    page.wait_for_function("document.getElementById('out').className === 'bad'")
    check("chapter 1: a Python error is explained", "slop" in text("out"))
    page.click("#reset")

    current = page.locator("#menulist a[aria-current=page]")
    check("chapter 1: the menu marks this chapter", current.count() == 1 and current.get_attribute("href") == "linear-regression.html")
    common_checks(page, url, errors, "chapter 1")
    page.close()


def test_polynomial_regression(browser, base):
    page = browser.new_page(viewport={"width": 1280, "height": 850})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    url = base + "polynomial-regression.html"
    page.goto(url)
    text = lambda i: page.inner_text("#" + i)
    page.wait_for_function(
        "/come from|could not/.test(document.getElementById('state').textContent)", timeout=120000)
    check("chapter 2: Python starts", "come from" in text("state"))
    page.wait_for_function("!document.getElementById('out').hidden")
    # Degree 3, 20 days, noise 8: values computed beforehand with NumPy on the same random draws.
    check("chapter 2: first Python result (hidden days: 114.0)", "hidden days: 114.0" in text("out"))

    def settings(degree, days):
        page.evaluate("""([k, n]) => {
          for (const [key, v] of [['degree', k], ['days', n]]) {
            const s = document.querySelector(`[data-ctl=${key}] input`);
            s.value = v; s.dispatchEvent(new Event('input')) } }""", [degree, days])
        before = text("nums")
        page.wait_for_timeout(1200)
        check(f"chapter 2: the page and Python agree (degree {degree}, {days} days)", before == text("nums"))

    settings(1, 20)
    check("chapter 2: degree 1 is too stiff", "Too stiff" in text("say"))
    settings(14, 20)
    check("chapter 2: degree 14 with 20 days overfits", "memorising" in text("say"))
    settings(7, 20)
    check("chapter 2: challenge step 1", page.get_attribute("#g1", "class") == "ok")
    settings(15, 150)
    check("chapter 2: challenge step 2", page.get_attribute("#g2", "class") == "ok")
    check("chapter 2: challenge solved", "You did it" in text("won"))
    settings(15, 10)
    check("chapter 2: degree capped at n_days - 1", "(asked 15)" in text("nums"))

    page.fill("#code", page.input_value("#code").replace("np.polyfit", "np.polyfitt", 1))
    page.click("#run")
    page.wait_for_function("document.getElementById('out').className === 'bad'")
    check("chapter 2: a Python error is explained", "polyfitt" in text("out"))

    page.fill("#code", "while True:\n    pass\n")
    page.click("#run")
    page.wait_for_function("/Stopped after 10 seconds/.test(document.getElementById('out').textContent)", timeout=20000)
    check("chapter 2: an endless loop is stopped after 10 seconds", True)
    page.wait_for_function("/ready again/.test(document.getElementById('state').textContent)", timeout=120000)
    check("chapter 2: Python restarts after the stop", True)
    page.click("#reset")
    page.wait_for_timeout(1500)
    check("chapter 2: Reset brings the first result back", "114" in text("nums"))

    current = page.locator("#menulist a[aria-current=page]")
    check("chapter 2: the menu marks this chapter", current.count() == 1 and current.get_attribute("href") == "polynomial-regression.html")
    common_checks(page, url, errors, "chapter 2")
    page.close()


def test_logistic_regression(browser, base):
    page = browser.new_page(viewport={"width": 1280, "height": 850})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    url = base + "logistic-regression.html"
    page.goto(url)
    text = lambda i: page.inner_text("#" + i)
    page.wait_for_function(
        "/come from|could not/.test(document.getElementById('state').textContent)", timeout=120000)
    check("chapter 3: the e-mails load and Python starts", "come from" in text("state"))
    check("chapter 3: the data table shows real e-mails", page.locator("#rows tr").count() == 6)
    page.wait_for_function("!document.getElementById('out').hidden")
    # Threshold 0.5, 300 steps, 2 clues: values computed beforehand with NumPy on data/spambase.json.
    check("chapter 3: first Python result (68 lost, 119 in the inbox)",
          "spam folder: 68 of 621" in text("out") and "inbox: 119 of 379" in text("out"))

    def settings(threshold, steps, clues):
        page.evaluate("""([t, n]) => {
          for (const [key, v] of [['threshold', t], ['steps', n]]) {
            const s = document.querySelector(`#experiment [data-ctl=${key}] input`);
            s.value = v; s.dispatchEvent(new Event('input')) } }""", [threshold, steps])
        if clues:
            page.click("#use2" if clues == 2 else "#use57")
        before = text("cm")
        page.wait_for_timeout(2000)
        check(f"chapter 3: the page and Python agree (threshold {threshold}, {steps} steps, {clues or 'chosen'} clues)", before == text("cm"))

    settings(0.05, 300, 2)
    check("chapter 3: a low threshold is strict", "strict" in text("say"))
    settings(0.5, 0, 2)
    check("chapter 3: with no step, every probability is 0.5", "learned nothing" in text("say"))
    settings(0.9, 300, 2)
    check("chapter 3: 0.9 is careful but not the best", page.get_attribute("#g1", "class") != "ok" and "careful" in text("say"))
    settings(0.86, 300, 2)
    check("chapter 3: challenge step 1 (0.86, 2 clues)", page.get_attribute("#g1", "class") == "ok")
    settings(0.5, 300, 57)
    check("chapter 3: with 57 clues, no map but a note", page.is_hidden("#mapbox") and page.is_visible("#nomap"))
    check("chapter 3: 57 clues lose fewer real messages (29)", "29" in page.inner_text("#c01"))
    settings(0.99, 300, 57)
    check("chapter 3: challenge step 2 (0.99, 57 clues)", page.get_attribute("#g2", "class") == "ok")
    check("chapter 3: challenge solved", "You did it" in text("won") and "31%" in text("won") and "45%" in text("won"))

    page.click("#calmSpam")
    check("chapter 3: a careful spammer reaches the inbox", text("askSay").startswith("Inbox"))

    # Choosing other clues with the checkboxes: the code follows, and the map adapts to any pair.
    settings(0.5, 300, 2)
    page.check("#picklist input[value='free']")
    page.wait_for_timeout(300)
    check("chapter 3: a ticked clue is written into the code", 'chosen = ["!", "capitals_longest", "free"]' in page.input_value("#code"))
    check("chapter 3: with 3 clues, no map but a note", page.is_hidden("#mapbox") and "3 dimensions" in text("nomap"))
    page.check("#picklist input[value='$']")
    page.uncheck("#picklist input[value='!']")
    page.uncheck("#picklist input[value='capitals_longest']")
    settings(0.5, 300, None)
    check("chapter 3: any pair of clues gets its own map", page.is_visible("#mapbox") and "“free” (% of words)" in page.text_content("#map")
          and "“$” (% of characters)" in page.text_content("#map"))
    page.check("#pickall")
    page.wait_for_timeout(300)
    check("chapter 3: 'All 57 clues' writes chosen = \"all\"", 'chosen = "all"' in page.input_value("#code"))
    page.fill("#code", page.input_value("#code").replace('chosen = "all"', 'chosen = ["free", "fre"]', 1))
    page.click("#run")
    page.wait_for_function("document.getElementById('out').className === 'bad'")
    check("chapter 3: an unknown clue is explained", "Unknown clue 'fre'" in text("out"))
    page.click("#reset")
    page.wait_for_timeout(1500)

    page.fill("#code", page.input_value("#code").replace("np.log10", "np.logten", 1))
    page.click("#run")
    page.wait_for_function("document.getElementById('out').className === 'bad'")
    check("chapter 3: a Python error is explained", "logten" in text("out"))

    page.fill("#code", "while True:\n    pass\n")
    page.click("#run")
    page.wait_for_function("/Stopped after 10 seconds/.test(document.getElementById('out').textContent)", timeout=20000)
    check("chapter 3: an endless loop is stopped after 10 seconds", True)
    page.wait_for_function("/ready again/.test(document.getElementById('state').textContent)", timeout=120000)
    page.click("#reset")
    page.wait_for_timeout(2000)
    check("chapter 3: Reset brings the first result back", "68 real messages lost, 119 spams" in text("say"))

    current = page.locator("#menulist a[aria-current=page]")
    check("chapter 3: the menu marks this chapter", current.count() == 1 and current.get_attribute("href") == "logistic-regression.html")
    common_checks(page, url, errors, "chapter 3")
    page.close()


def test_regression_tree(browser, base):
    page = browser.new_page(viewport={"width": 1280, "height": 850})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    url = base + "regression-tree.html"
    page.goto(url)
    text = lambda i: page.inner_text("#" + i)
    page.wait_for_function(
        "/come from|could not/.test(document.getElementById('state').textContent)", timeout=120000)
    check("chapter 4: the days load and Python starts", "come from" in text("state"))
    check("chapter 4: the data table shows real days", page.locator("#rows tr").count() == 6)
    page.wait_for_function("!document.getElementById('out').hidden")
    # Depth 2, 2 clues: values computed beforehand with NumPy on data/bikes.json.
    check("chapter 4: first Python result (887 and 766 bikes)",
          "learned from: 887 bikes" in text("out") and "hidden days: 766 bikes" in text("out"))
    check("chapter 4: the first question is about the temperature", text("tree").startswith("Colder than 17.8 °C?"))
    check("chapter 4: with 2 clues, one staircase per year and no note", page.is_hidden("#fitnote"))

    def settings(depth, clues):
        page.evaluate("""([d, c]) => {
          for (const [key, v] of [['depth', d], ['clues', c]]) {
            const s = document.querySelector(`#experiment [data-ctl=${key}] input`);
            s.value = v; s.dispatchEvent(new Event('input')) } }""", [depth, clues])
        before = (text("nums"), text("tree"))
        page.wait_for_function("document.getElementById('run').textContent === 'Run'")
        page.wait_for_timeout(1000)
        page.wait_for_function("document.getElementById('run').textContent === 'Run'")
        # The same numbers, and the same tree, question by question.
        check(f"chapter 4: the page and Python agree (depth {depth}, {clues} clues)", before == (text("nums"), text("tree")))
    # All 30 settings (depth 1 to 15, 2 or 4 clues) were checked once the same way, on 2026-12-29: no difference.

    settings(1, 2)
    check("chapter 4: depth 1 is too simple", "Too simple" in text("say"))
    settings(15, 2)
    check("chapter 4: depth 15 memorises", "memorising" in text("say") and "single day" in text("tsum"))
    settings(3, 2)
    check("chapter 4: challenge step 1 (depth 3, 2 clues)", page.get_attribute("#g1", "class") == "ok")
    settings(6, 4)
    check("chapter 4: challenge step 2 (depth 6, 4 clues)", page.get_attribute("#g2", "class") == "ok")
    check("chapter 4: challenge solved", "You did it" in text("won") and "670" in text("won") and "628" in text("won"))
    check("chapter 4: with 4 clues, a note replaces the staircases", page.is_visible("#fitnote"))
    check("chapter 4: the tree keeps a leaf for Hurricane Sandy alone", "that day alone" in text("sandy"))

    page.click("#opts button[data-g='0']")
    page.click("#reply button[data-k='1']")
    page.wait_for_timeout(300)
    check("chapter 4: the prediction buttons show the first question",
          "Exactly" in text("reply") and text("tree").startswith("Colder than 17.8 °C?") and "1 question in all" in text("tsum"))

    page.evaluate("v => { const s = document.getElementById('askT'); s.value = v; s.dispatchEvent(new Event('input')) }", 45)
    check("chapter 4: beyond the hottest day, the tree cannot extrapolate", "never learned" in text("askSay"))
    page.select_option("#askY", "2013")
    check("chapter 4: 2013 gets a 2012 forecast", "never seen 2013" in text("askSay"))

    page.fill("#code", page.input_value("#code").replace("np.unique", "np.uniq", 1))
    page.click("#run")
    page.wait_for_function("document.getElementById('out').className === 'bad'")
    check("chapter 4: a Python error is explained", "uniq" in text("out"))

    page.fill("#code", "while True:\n    pass\n")
    page.click("#run")
    page.wait_for_function("/Stopped after 10 seconds/.test(document.getElementById('out').textContent)", timeout=20000)
    check("chapter 4: an endless loop is stopped after 10 seconds", True)
    page.wait_for_function("/ready again/.test(document.getElementById('state').textContent)", timeout=120000)
    page.click("#reset")
    page.wait_for_timeout(2000)
    check("chapter 4: Reset brings the first result back", "766" in text("nums") and "887" in text("nums"))

    current = page.locator("#menulist a[aria-current=page]")
    check("chapter 4: the menu marks this chapter", current.count() == 1 and current.get_attribute("href") == "regression-tree.html")
    common_checks(page, url, errors, "chapter 4")
    page.close()


def test_chapter_list_matches():
    """The list of chapters in common.js and in this file must stay the same."""
    js = (ROOT / "common.js").read_text(encoding="utf-8")
    found = re.findall(r"\['([a-z-]+)', '([^']+)'", js)
    check("common.js lists the same chapters as the tests", found == CHAPTERS)


def main():
    test_chapter_list_matches()
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        test_cover(browser, base)
        test_linear_regression(browser, base)
        test_polynomial_regression(browser, base)
        test_logistic_regression(browser, base)
        test_regression_tree(browser, base)
        for i, (slug, title) in enumerate(CHAPTERS):
            if slug not in READY:
                test_soon(browser, base, i, slug, title)
        browser.close()
    server.shutdown()
    print()
    print(f"{len(failures)} failure(s)" if failures else "All tests passed.")
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
