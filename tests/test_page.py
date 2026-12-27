"""Tests de la page dans un vrai navigateur, avec le vrai Python (Pyodide).

PYODIDE_URL permet d'utiliser une copie de Pyodide servie ailleurs que sur jsDelivr.
"""
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CDN = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            return super().do_GET()
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        assert CDN in page, "adresse de Pyodide introuvable dans index.html"
        body = page.replace(CDN, os.environ.get("PYODIDE_URL", CDN)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def check(name, ok):
    print(("ok     " if ok else "ÉCHEC  ") + name)
    assert ok, name


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 850})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        text = lambda i: page.inner_text("#" + i)
        page.wait_for_function(
            "/come from|could not/.test(document.getElementById('state').textContent)", timeout=120000)
        check("Python démarre", "come from" in text("state"))
        page.wait_for_function("!document.getElementById('out').hidden")
        check("résultat Python de départ", "99.7" in text("out"))

        def settings(lr, steps):
            page.evaluate("""([a, b]) => {
              const s = document.querySelectorAll('[data-ctl] input');
              [a, b].forEach((v, i) => { s[i].value = v; s[i].dispatchEvent(new Event('input')) }) }""", [lr, steps])
            before = text("nums")
            page.wait_for_timeout(1200)
            check(f"page et Python d'accord (pas {lr}, {steps} étapes)", before == text("nums"))

        settings(0.2, 19)
        check("défi réussi", "You did it" in text("won"))
        settings(1.05, 60)
        check("un pas trop grand explose", "exploded" in text("say"))

        page.fill("#code", page.input_value("#code").replace("slope * x", "slop * x", 1))
        page.click("#run")
        page.wait_for_function("document.getElementById('out').className === 'bad'")
        check("erreur Python expliquée", "slop" in text("out"))
        page.click("#reset")

        for width in (1280, 390):
            for scheme in ("light", "dark"):
                page.set_viewport_size({"width": width, "height": 850})
                page.emulate_media(color_scheme=scheme)
                page.wait_for_timeout(200)
                extra = page.evaluate("document.documentElement.scrollWidth - innerWidth")
                check(f"pas de débordement ({width} px, {scheme})", extra <= 0)
        check("aucune erreur JavaScript", not errors)
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    main()
