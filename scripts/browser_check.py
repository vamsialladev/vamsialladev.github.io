"""Headless browser check of every public page: axe-core accessibility, 375 px and 1280 px, light and dark.

Usage (CI serves the checkout on port 8080 first):
    python scripts/browser_check.py --base http://localhost:8080 --axe node_modules/axe-core/axe.min.js

On your own computer, let it serve the site itself and use two browsers:
    python scripts/browser_check.py --serve --jobs 2 --axe path/to/axe.min.js

--serve matters with more than one browser: `python -m http.server` keeps only 5 connections waiting and refuses
the rest. A refused image can look like a horizontal scrollbar.

For each page, width (375, 1280) and color scheme (light, dark) it fails on:
- any axe-core violation (WCAG 2.0/2.1 A and AA rules),
- a horizontal scrollbar (content wider than the viewport),
- a console error or a Content-Security-Policy violation from this site,
- one of this site's own files (image, CSS, JS, font, data) that does not load. Files on other sites are ignored.

Before judging, each page is scrolled to the bottom one screen at a time, so images with loading="lazy" are requested
too. It then waits for every image to finish, and an image of this site's own that ends up broken also fails.

axe is run with page.evaluate, which the page's CSP does not block, so the CSP stays fully enforced.
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
# The wake page hands off to the Cloud Run demo; it is checked live, not here.
SKIP = {"loyalty-demo.html", "projects/index.html"}
WIDTHS = (375, 1280)
SCHEMES = ("light", "dark")
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]
# Scroll down a screen at a time so lazy images are requested, wait for every image (5 s each at most), go back to
# the top, and return the address of each image that finished without loading.
SCROLL_ALL = """async () => {
  const pause = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 50)));
  for (let y = 0; y < document.documentElement.scrollHeight; y += window.innerHeight) {
    window.scrollTo({top: y, behavior: "instant"});
    await pause();
  }
  window.scrollTo({top: document.documentElement.scrollHeight, behavior: "instant"});
  await pause();
  await Promise.all([...document.images].filter(i => !i.complete).map(i => new Promise(r => {
    i.addEventListener("load", r, {once: true});
    i.addEventListener("error", r, {once: true});
    setTimeout(r, 5000);
  })));
  window.scrollTo({top: 0, behavior: "instant"});
  return [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.currentSrc || i.src);
}"""


def pages() -> list[str]:
    found = [p.relative_to(ROOT).as_posix() for p in [*ROOT.glob("*.html"), *ROOT.glob("projects/*.html"),
                                                         *ROOT.glob("notes/*.html")]]
    return sorted(p for p in found if p not in SKIP)


def own_error(text: str, base: str) -> bool:
    """A console error that belongs to this site, not to a blocked or offline third party."""
    third_party = ("gc.zgo.at", "goatcounter", "net::ERR_", "Failed to load resource")
    if "Content-Security-Policy" in text or "Refused to" in text:
        return True
    return not any(t in text for t in third_party)


def own_file(url: str, base: str) -> bool:
    return urlsplit(url)[:2] == urlsplit(base)[:2]


class Server(ThreadingHTTPServer):
    request_queue_size = 128


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass


def check(base: str, axe: str, combo: tuple[str, int]) -> list[dict]:
    """Check every page in one browser, for one color scheme and width."""
    scheme, width = combo
    axe_src = Path(axe).read_text(encoding="utf-8")
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme,
                                  reduced_motion="reduce")
        for rel in pages():
            page = ctx.new_page()
            errors: list[str] = []
            page.on("console", lambda m, e=errors: e.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda exc, e=errors: e.append(f"pageerror: {exc}"))
            missing: list[str] = []
            page.on("requestfailed", lambda q, m=missing: m.append(f"{q.url} ({q.failure})")
                    if own_file(q.url, base) else None)
            page.on("response", lambda a, m=missing: m.append(f"{a.url} (HTTP {a.status})")
                    if a.status >= 400 and own_file(a.url, base) else None)
            page.goto(f"{base}/{rel}", wait_until="load")
            broken = [u for u in page.evaluate(SCROLL_ALL) if own_file(u, base)]
            missing += [f"{u} (image did not load)" for u in broken if not any(m.startswith(u) for m in missing)]
            page.evaluate(axe_src + "\n;0")
            axe_found = page.evaluate(
                "async (tags) => { const r = await axe.run(document, {runOnly: {type: 'tag', values: tags}});"
                " return r.violations.map(v => ({id: v.id, impact: v.impact, nodes: v.nodes.length,"
                " target: v.nodes[0] && v.nodes[0].target.join(' ')})); }", TAGS)
            overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            own = [e for e in errors if own_error(e, base)]
            ok = not axe_found and overflow <= 1 and not own and not missing
            results.append({"page": rel, "width": width, "scheme": scheme, "axe": axe_found,
                            "overflow_px": overflow, "console_errors": own, "missing_files": missing, "ok": ok})
            if not ok:
                print(f"FAIL {rel} {width}px {scheme}: axe={axe_found} overflow={overflow}px errors={own} "
                      f"missing={missing}", flush=True)
            page.close()
        browser.close()
    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    where = ap.add_mutually_exclusive_group()
    where.add_argument("--base", default="http://localhost:8080")
    where.add_argument("--serve", action="store_true", help="serve this checkout on a free port during the check")
    ap.add_argument("--axe", required=True)
    ap.add_argument("--jobs", type=int, default=1, help="browsers to run at the same time (default 1)")
    ap.add_argument("--json", help="write every result to this file")
    args = ap.parse_args()
    server = None
    if args.serve:
        server = Server(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        args.base = f"http://127.0.0.1:{server.server_address[1]}"
    run = partial(check, args.base, args.axe)
    combos = [(scheme, width) for scheme in SCHEMES for width in WIDTHS]
    if args.jobs > 1:
        with ProcessPoolExecutor(args.jobs) as pool:
            parts = list(pool.map(run, combos))
    else:
        parts = [run(c) for c in combos]
    if server:
        server.shutdown()
    results = [row for part in parts for row in part]
    failures = sum(not row["ok"] for row in results)
    n = len(results)
    print(f"{n - failures}/{n} page checks passed "
          f"({len(pages())} pages x {len(WIDTHS)} widths x {len(SCHEMES)} schemes)")
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
