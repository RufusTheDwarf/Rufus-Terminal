"""Chromium regression tests against the generated files and their local CSP."""
import argparse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

from catalogue import PROJECTS, PUBLIC, SOFTWARE, asset, href
from check import page_url

SIZES = [(320, 568), (375, 812), (768, 1024), (800, 600), (1024, 768),
         (1280, 1024), (1440, 900), (1920, 1080)]


class Preview(SimpleHTTPRequestHandler):
    policies = [line.split(": ", 1)[1] for line in (PUBLIC / "_headers").read_text().splitlines()
                if line.strip().startswith("Content-Security-Policy:")]

    def end_headers(self):
        self.send_header("Content-Security-Policy", self.policies[int(self.path.startswith("/lab/"))])
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def copyfile(self, source, outputfile):
        # A viewport change or navigation can cancel an in-flight image request.
        # The matrix separately forces every image to decode on each page.
        try:
            super().copyfile(source, outputfile)
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            pass

    def log_message(self, *_):
        pass


@contextmanager
def preview():
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Preview, directory=str(PUBLIC))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def overflow(page, context):
    if not page.evaluate("document.documentElement.scrollWidth <= innerWidth"):
        wide = page.evaluate("""() => Array.from(document.querySelectorAll('body *'))
            .filter(e => e.getBoundingClientRect().right > innerWidth + 1 && !e.closest('.scroll'))
            .slice(0,8).map(e => [e.tagName, String(e.className), e.getBoundingClientRect().right])""")
        raise AssertionError((context, wide))


def listen(page, errors):
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("response", lambda res: errors.append((res.url, res.status)) if res.status >= 400 else None)


def matrix(browser, base, errors, screenshot):
    count = 0
    files = sorted(PUBLIC.rglob("*.html"))
    for mode in ("auto", "light", "dark"):
        page = browser.new_page(color_scheme="dark", reduced_motion="reduce")
        listen(page, errors)
        page.goto(base + "/")
        if mode != "auto":
            page.select_option("#theme-select", mode)
        else:
            assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--surface').trim()") == "#fff"
        if screenshot:
            name = Path(screenshot)
            path = name if mode == "auto" else name.with_name(f"{name.stem}-{mode}{name.suffix}")
            page.screenshot(path=path, full_page=True)
        for file in files:
            page.goto(base + page_url(file))
            assert page.locator("h1").count() == 1, file
            assert page.input_value("#theme-select") == mode
            assert page.locator("html").get_attribute("data-theme") == (None if mode == "auto" else mode)
            assert page.evaluate("""async () => {
              await document.fonts.ready;
              await Promise.all(Array.from(document.images, i => { i.loading = "eager"; return i.decode() }));
              return [...document.querySelectorAll('use')].every(x => x.getBBox().width > 0);
            }"""), file
            for width, height in SIZES:
                page.set_viewport_size({"width": width, "height": height})
                overflow(page, (mode, width, file))
                count += 1
            page.set_viewport_size({"width": 768, "height": 1024})
            page.evaluate("document.documentElement.style.fontSize='200%'")
            overflow(page, (mode, "200%", file))
        page.close()
    print(f"OK: {count} page/theme/viewport combinations, plus {len(files)*3} at 200% text.", flush=True)


def interactions(browser, base, errors):
    page = browser.new_page()
    listen(page, errors)
    page.goto(base + "/")
    assert page.title() == "Terminal | Le site personnel de Rufus"
    assert page.locator(".home").is_visible()
    page.keyboard.press("Tab")
    assert page.locator(".skip").evaluate("e => e === document.activeElement")
    page.keyboard.press("Enter")
    assert page.locator("main").evaluate("e => e === document.activeElement")
    query = page.locator("#portal-search")
    query.focus()
    assert query.evaluate("e => e === document.activeElement")
    query.fill("sECURITé")
    query.press("Enter")
    page.wait_for_url("**/recherche/?q=*")
    assert page.locator("#results li:visible").count() > 0
    page.goto(base + "/recherche/?q=DOCKER")
    assert page.locator('#results a[href="/projets/docker-network-toolkit/"]').is_visible()
    page.goto(base + "/recherche/?q=%3Cimg%20src=x%3E")
    assert page.locator("#hits img").count() == 0 and page.locator("#hits").inner_text().startswith("0 ")
    page.goto(base + "/projets/")
    rows = page.locator(".project:visible")
    assert rows.count() == len(PROJECTS)
    for key in ("security", "android", "network", "infra"):
        page.locator(f'[data-filter="{key}"]').click()
        assert rows.count() == sum(key in (p["category"], p.get("topic")) for p in PROJECTS)
        assert "?category=" + key in page.url
    page.reload()
    assert rows.count() == sum(p["category"] == "infra" for p in PROJECTS)
    page.locator('[data-filter="all"]').click()
    page.fill("#project-search", "cinema")
    assert rows.count() == 1
    page.fill("#project-search", "parfum")
    assert rows.count() == 1
    page.fill("#project-search", "no-match-zzzz")
    assert page.locator("#empty").is_visible()
    page.goto(base + "/")
    command = page.locator("#terminal-input")
    for value in ("help", "whoami", "now", "<img src=x onerror=alert(1)>"):
        command.fill(value)
        command.press("Enter")
    output = page.locator("#terminal-output")
    assert all(word in output.inner_text() for word in ("whoami", "RufusTheDwarf", "Cloud Project"))
    assert output.locator("img").count() == 0
    command.press("ArrowUp")
    assert command.input_value() == "<img src=x onerror=alert(1)>"
    command.fill("clear")
    command.press("Enter")
    assert output.inner_text() == ""
    page.select_option("#theme-select", "light")
    page.reload()
    assert page.input_value("#theme-select") == "light"
    page.select_option("#theme-select", "auto")
    command.fill("cd archives")
    command.press("Enter")
    page.wait_for_url(base + "/archives/")
    assert page.locator("html").get_attribute("data-theme") is None
    page.goto(base + "/apps/")
    for name in ("FlashArchive-Setup.exe", "RUX.exe"):
        assert page.locator(f'a[href$="/{name}"]').count() == 1
    page.goto(base + "/telechargements/")
    for p in SOFTWARE:
        primary = next(d["asset"] for d in p["downloads"] if d.get("primary"))
        assert page.locator(f'a[href="{asset(p,primary)}"]').count() == 1
    page.goto(base + "/projets/flash-archive/")
    assert page.locator('a[href$="/SHA256SUMS.txt"]').count() == 1
    page.close()
    page = browser.new_page(viewport={"width": 320, "height": 568})
    listen(page, errors)
    page.goto(base + "/")
    assert page.locator(".news .scroll").evaluate("e => e.scrollWidth <= e.clientWidth")
    page.locator(".jump").click()
    assert page.url.endswith("#rubriques")
    page.close()
    page = browser.new_page(java_script_enabled=False, viewport={"width": 320, "height": 568})
    listen(page, errors)
    for file in sorted(PUBLIC.rglob("*.html")):
        page.goto(base + page_url(file))
        assert page.locator("h1").is_visible()
        overflow(page, ("no-js", file))
    page.goto(base + "/projets/")
    assert page.locator(".project:visible").count() == len(PROJECTS)
    assert not page.locator("#project-controls").is_visible()
    page.goto(base + "/plan-du-site/")
    for project in PROJECTS:
        assert page.locator(f'main a[href="{href(project)}"]').is_visible()
    page.goto(base + "/recherche/?q=docker")
    assert page.locator("#results li:visible").count() > len(PROJECTS)
    page.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chromium")
    parser.add_argument("--screenshot")
    args = parser.parse_args()
    with sync_playwright() as pw, preview() as base:
        browser = pw.chromium.launch(executable_path=args.chromium)
        errors = []
        matrix(browser, base, errors, args.screenshot)
        interactions(browser, base, errors)
        assert not errors, errors[:5]
        browser.close()
        print("OK: images, keyboard, terminal, filters, storage, search, downloads and no-JS.")


if __name__ == "__main__":
    main()
