"""Headless browser check of every public page: axe-core accessibility, 375 px and 1280 px, light and dark.

Usage (CI serves the checkout on port 8080 first):
    python scripts/browser_check.py --base http://localhost:8080 --axe node_modules/axe-core/axe.min.js

For each page, width (375, 1280) and color scheme (light, dark) it fails on:
- any axe-core violation (WCAG 2.0/2.1 A and AA rules),
- a horizontal scrollbar (content wider than the viewport),
- a console error or a Content-Security-Policy violation from this site (third-party network noise is ignored).

axe is run with page.evaluate, which the page's CSP does not block, so the CSP stays fully enforced.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
# The wake page hands off to the Cloud Run demo; it is checked live, not here.
SKIP = {"loyalty-demo.html"}
WIDTHS = (375, 1280)
SCHEMES = ("light", "dark")
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]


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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8080")
    ap.add_argument("--axe", required=True)
    ap.add_argument("--json", help="write every result to this file")
    args = ap.parse_args()
    axe_src = Path(args.axe).read_text(encoding="utf-8")
    results, failures = [], 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in SCHEMES:
            for width in WIDTHS:
                ctx = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme,
                                          reduced_motion="reduce")
                for rel in pages():
                    page = ctx.new_page()
                    errors: list[str] = []
                    page.on("console", lambda m, e=errors: e.append(m.text) if m.type == "error" else None)
                    page.on("pageerror", lambda exc, e=errors: e.append(f"pageerror: {exc}"))
                    page.goto(f"{args.base}/{rel}", wait_until="load")
                    page.evaluate(axe_src + "\n;0")
                    axe = page.evaluate(
                        "async (tags) => { const r = await axe.run(document, {runOnly: {type: 'tag', values: tags}});"
                        " return r.violations.map(v => ({id: v.id, impact: v.impact, nodes: v.nodes.length,"
                        " target: v.nodes[0] && v.nodes[0].target.join(' ')})); }", TAGS)
                    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                    own = [e for e in errors if own_error(e, args.base)]
                    ok = not axe and overflow <= 1 and not own
                    failures += not ok
                    results.append({"page": rel, "width": width, "scheme": scheme, "axe": axe,
                                    "overflow_px": overflow, "console_errors": own, "ok": ok})
                    if not ok:
                        print(f"FAIL {rel} {width}px {scheme}: axe={axe} overflow={overflow}px errors={own}")
                    page.close()
                ctx.close()
        browser.close()
    n = len(results)
    print(f"{n - failures}/{n} page checks passed ({len(pages())} pages x {len(WIDTHS)} widths x {len(SCHEMES)} schemes)")
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
