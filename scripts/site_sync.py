"""Keep every page in step with data/site.json: the nav and More menu, the footer pages, the Home cards and latest
notes, the Notes list, sitemap.xml and feed.xml; and the no-JavaScript stage cards with data/projects.json.
Standard library only.

    python scripts/site_sync.py          # rewrite the shared blocks, sitemap.xml and feed.xml
    python scripts/site_sync.py --check  # exit 1 if anything is out of date (used in CI)

Shared blocks sit between markers like <!--s:nav--> ... <!--/s:nav--> in the HTML.

Stage counts come from data/projects.json too. On the pages in COUNT_PAGES, every "<number word> stages" is the
number of published stages ("Live demo" or "Published"), and every "<number word> of them live", "... of them have
a live" or "... have a live demo" is the number of stages tagged "Live demo". The tag and the count mean the same
thing: a stage is tagged "Live demo" exactly when it has a live demo of its own, a live link to an app no earlier
stage links (a GitHub page, such as a scheduled health check, is monitoring, not a demo; a stage that links only an
earlier stage's app is "Published"). --validate fails if a tag disagrees with the stage's links or a page's stated
count disagrees with the tags. A stage tagged "Next" gets a card but is not published: it is not counted, need not be
on Start here, and may link only to pages of this site. Add a stage to data/projects.json, run this script, and
the counts follow; CI's --check fails if a page is behind.
"""

import html
import json
import re
import sys
from datetime import date
from email.utils import format_datetime
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
URL = DATA["url"]
SECTIONS = [s for s in DATA["sections"] if s["published"]]
NOTES = sorted(DATA["notes"], key=lambda n: n["date"], reverse=True)
CHEVRON = ('<svg class="chev" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
           'stroke-width="2"><path d="m6 9 6 6 6-6"/></svg>')


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def month_year(iso: str) -> str:
    return date.fromisoformat(iso).strftime("%B %Y")


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def section_of(path: str) -> str | None:
    """Which section a page belongs to, for aria-current."""
    for s in DATA["sections"]:
        if s["url"] == path:
            return s["id"]
    if path.startswith("projects/"):
        return "projects"
    if path.startswith("notes/"):
        return "notes"
    return None


# ---------- blocks ----------
def link(root: str, s: dict, active: str | None) -> str:
    current = ' aria-current="page"' if s["id"] == active else ""
    return f'<a href="{root}{s["url"]}"{current}>{esc(s["title"])}</a>'


def nav(root: str, active: str | None) -> str:
    main = "".join(f"<li>{link(root, s, active)}</li>" for s in SECTIONS if s["nav"] == "main")
    more = [s for s in SECTIONS if s["nav"] == "more"]
    if not more:
        return main
    has_current = any(s["id"] == active for s in more)
    items = "".join(f"<li>{link(root, s, active)}</li>" for s in more)
    return (f'{main}<li class="more{" current" if has_current else ""}">'
            f'<span class="more-title" aria-hidden="true">More</span>'
            f'<button class="more-btn" type="button" aria-expanded="false" aria-controls="more-menu">More{CHEVRON}</button>'
            f'<ul id="more-menu" class="more-menu">{items}</ul></li>')


def footer_pages(root: str) -> str:
    return "".join(f'<li><a href="{root}{s["url"]}">{esc(s["title"])}</a></li>' for s in SECTIONS if s["nav"] == "more")


def threads(root: str) -> str:
    cards = sorted((s for s in SECTIONS if s.get("card")), key=lambda s: s["card"]["n"])
    return "".join(
        f'<li><a class="card thread" href="{root}{s["url"]}"><span class="thread-n">{s["card"]["n"]:02d}</span>'
        f'<span class="thread-label">{esc(s["card"]["label"])}</span>'
        f'<span class="thread-headline">{esc(s["card"]["headline"])}</span><span class="thread-arrow" aria-hidden="true">→</span></a></li>'
        for s in cards
    )


def note_card(root: str, n: dict, heading: str = "h3") -> str:
    return (f'<li data-category="{esc(n["category"])}"><a class="card note-card" href="{root}{n["url"]}">'
            f'<span class="note-meta">{esc(n["category"])} · {month_year(n["date"])}</span>'
            f'<{heading}>{esc(n["title"])}</{heading}><p>{esc(n["subtitle"])}</p><span class="arrow-link">Read →</span></a></li>')


def latest_notes(root: str, limit: int = 2) -> str:
    return "".join(note_card(root, n) for n in NOTES[:limit])


def notes_list(root: str) -> str:
    used = [c for c in DATA["note_categories"] if any(n["category"] == c for n in NOTES)]
    chips = "".join(f'<li><button class="chip" type="button" aria-pressed="false" data-filter="{esc(c)}">{esc(c)}</button></li>'
                    for c in used)
    return (f'<div class="chips" role="group" aria-label="Filter notes by category"><ul>'
            f'<li><button class="chip" type="button" aria-pressed="true" data-filter="">All</button></li>{chips}</ul></div>'
            f'<ul class="note-list" data-notes>{"".join(note_card(root, n, "h2") for n in NOTES)}</ul>'
            f'<p class="small notes-empty" role="status" aria-live="polite"></p>')


BLOCKS = {"nav": nav, "footer-pages": lambda root, active: footer_pages(root),
          "threads": lambda root, active: threads(root), "latest-notes": lambda root, active: latest_notes(root),
          "notes-list": lambda root, active: notes_list(root)}


def wrap(name: str, inner: str) -> str:
    return f"<!--s:{name}-->{inner}<!--/s:{name}-->"


# ---------- files ----------
def sitemap() -> str:
    urls = [s["url"] for s in SECTIONS if s["id"] != "home"] + DATA["sitemap_extra"] + [n["url"] for n in NOTES]
    rows = [f"  <url><loc>{URL}/</loc><lastmod>{DATA['updated']}</lastmod></url>"]
    rows += [f"  <url><loc>{URL}/{u}</loc><lastmod>{DATA['updated']}</lastmod></url>" for u in urls]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def rfc822(iso: str) -> str:
    return format_datetime(datetime.fromisoformat(iso).replace(hour=12, tzinfo=timezone.utc))


def feed() -> str:
    items = "".join(
        f"""
    <item>
      <title>{esc(n["title"])}</title>
      <link>{URL}/{n["url"]}</link>
      <guid isPermaLink="true">{URL}/{n["url"]}</guid>
      <pubDate>{rfc822(n["date"])}</pubDate>
      <category>{esc(n["category"])}</category>
      <description>{esc(n["subtitle"])}</description>
    </item>"""
        for n in NOTES
    )
    built = rfc822(NOTES[0]["date"]) if NOTES else rfc822(DATA["updated"])
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Notes | Vamsi Alla</title>
    <link>{URL}/notes.html</link>
    <description>Short write-ups on building software and AI that holds up: what worked, what didn't, and the numbers behind it.</description>
    <language>en-us</language>
    <lastBuildDate>{built}</lastBuildDate>
    <atom:link href="{URL}/feed.xml" rel="self" type="application/rss+xml"/>{items}
  </channel>
</rss>
"""


PROJECTS = json.loads((ROOT / "data/projects.json").read_text(encoding="utf-8"))
LIVE = "Live demo"  # the tag for a stage with a live demo of its own; assets/site.js and style.css use the same text
STATUSES = (LIVE, "Published")
PENDING = ("Next",)  # shown as a card with its own tag, but not published: never counted, never in the stage range
WAKE = "Free hosting: if the app is asleep, click ‘wake up’ and give it about 30 seconds."


def is_live_link(label: str) -> bool:
    return label.endswith("(live)") or label in ("Live app", "Dashboard")


def stages(root: str, compact: bool) -> str:
    """The no-JavaScript copy of the stage cards: the same markup assets/site.js builds from data/projects.json."""
    items = []
    for s in PROJECTS["stages"]:
        tag = "tag live" if s["status"] == LIVE else "tag"
        li = (f'<li class="stage" data-status="{esc(s["status"])}"><div class="stage-top">'
              f'<span class="stage-num">{esc(str(s["stage"]))}</span><span class="{tag}">{esc(s["status"])}</span></div>'
              f'<h3>{esc(s["name"])}</h3><p>{esc(s["summary"] if compact else s["delivers"])}</p>')
        if not compact and s.get("links"):
            links = "".join(
                f'<a href="{esc(l["url"])}" rel="noopener noreferrer">{esc(l["label"])} →</a>' if l["url"].startswith("http")
                else f'<a href="{esc(root + l["url"])}">{esc(l["label"])} →</a>' for l in s["links"])
            li += f'<div class="links">{links}</div>'
            if any(is_live_link(l["label"]) for l in s["links"]):
                li += f'<p class="small wake-note">{esc(s.get("wake", WAKE))}</p>'
        items.append(li + "</li>")
    return "".join(items)


# ---------- stage counts ----------
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four twenty-five "
         "twenty-six twenty-seven twenty-eight twenty-nine thirty thirty-one").split()
NUMBER = "|".join(sorted(WORDS, key=len, reverse=True))
COUNT_PAGES = ("projects.html", "start-here.html")
STAGES_RE = re.compile(rf"\b({NUMBER})(?= stages\b)", re.I)
DEMOS_RE = re.compile(rf"\b({NUMBER})(?= (?:of them live\b|of them have a live\b|have a live demo\b))", re.I)


def published() -> list[dict]:
    return [s for s in PROJECTS["stages"] if s["status"] in STATUSES]


def own_demos() -> set[str]:
    """The stages with a live demo of their own, read from their links: a live link to an app no earlier stage links."""
    seen: set[str] = set()
    demos: set[str] = set()
    for s in published():
        urls = [l["url"].rstrip("/") for l in s.get("links", []) if is_live_link(l["label"])]
        if any(u not in seen and not u.startswith("https://github.com/") for u in urls):
            demos.add(str(s["stage"]))
        seen.update(urls)
    return demos


def stage_counts() -> tuple[int, int]:
    """(published stages, stages tagged "Live demo"), from data/projects.json; --validate checks the tags."""
    return len(published()), sum(s["status"] == LIVE for s in published())


def tag_problems() -> list[str]:
    """Each stage's tag against its links: "Live demo" exactly when it has a live demo of its own."""
    problems = []
    demos = own_demos()
    for s in PROJECTS["stages"]:
        if s["status"] in PENDING:  # nothing to publish yet, so it may link only to pages of this site
            problems += [f"data/projects.json: stage {s['stage']} is {s['status']!r} but links to {l['url']}"
                         for l in s.get("links", []) if l["url"].startswith("http")]
        elif s["status"] not in STATUSES:
            problems.append(f"data/projects.json: stage {s['stage']} has status {s['status']!r}, "
                            f"not one of {list(STATUSES + PENDING)}")
        elif (s["status"] == LIVE) != (str(s["stage"]) in demos):
            want = LIVE if str(s["stage"]) in demos else "Published"
            problems.append(f"data/projects.json: stage {s['stage']} is tagged {s['status']!r} but its links say "
                            f"{want!r} (a live demo of its own is a live link to an app no earlier stage links)")
    return problems


def stage_range() -> str:
    """The published stages as a short list, e.g. "PS, 0–13 and 16"."""
    named = [str(s["stage"]) for s in published() if not isinstance(s["stage"], int)]
    nums = sorted(s["stage"] for s in published() if isinstance(s["stage"], int))
    runs: list[list[int]] = []
    for n in nums:
        if runs and n == runs[-1][-1] + 1:
            runs[-1].append(n)
        else:
            runs.append([n])
    parts = named + [f"{r[0]}–{r[-1]}" if len(r) > 1 else str(r[0]) for r in runs]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def word(n: int, like: str) -> str:
    w = WORDS[n]
    return w[0].upper() + w[1:] if like[:1].isupper() else w


def sync_counts(text: str) -> str:
    stages_n, demos_n = stage_counts()
    text = STAGES_RE.sub(lambda m: word(stages_n, m.group(1)), text)
    return DEMOS_RE.sub(lambda m: word(demos_n, m.group(1)), text)


BLOCKS["stage-range"] = lambda root, active: stage_range()


def sync_page(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    root = "/" if rel == "404.html" else "../" * rel.count("/")
    active = section_of(rel)
    text = path.read_text(encoding="utf-8")
    for name, render in BLOCKS.items():
        text = re.sub(rf"<!--s:{name}-->.*?<!--/s:{name}-->", lambda m: wrap(name, render(root, active)), text, flags=re.S)
    if rel in COUNT_PAGES:  # before the stage cards are rewritten, so their own text from projects.json is untouched
        text = sync_counts(text)
    text = re.sub(r'(<ol class="stages( compact)?" data-stages>).*?(</ol>)',
                  lambda m: m.group(1) + stages(root, bool(m.group(2))) + m.group(3), text, flags=re.S)
    return text


def validate() -> list[str]:
    """Problems with sitemap.xml and feed.xml: well-formed XML, required RSS 2.0 fields, absolute URLs, every
    sitemap URL exists, and no unpublished section linked from any page, the sitemap or the feed."""
    import xml.etree.ElementTree as ET
    from email.utils import parsedate_to_datetime

    problems = []
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tree = ET.parse(ROOT / "sitemap.xml").getroot()
    if tree.tag != "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset":
        problems.append("sitemap: root is not <urlset>")
    for loc in tree.findall("s:url/s:loc", ns):
        url = loc.text or ""
        if not url.startswith(URL + "/"):
            problems.append(f"sitemap: not absolute: {url}")
        path = url[len(URL) + 1:] or "index.html"
        if not (ROOT / path).exists():
            problems.append(f"sitemap: missing file for {url}")
    for lastmod in tree.findall("s:url/s:lastmod", ns):
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", lastmod.text or ""):
            problems.append(f"sitemap: bad lastmod {lastmod.text}")
    rss = ET.parse(ROOT / "feed.xml").getroot()
    channel = rss.find("channel")
    if rss.tag != "rss" or rss.get("version") != "2.0" or channel is None:
        problems.append("feed: not RSS 2.0")
    else:
        for tag in ("title", "link", "description"):
            if not (channel.findtext(tag) or "").strip():
                problems.append(f"feed: channel has no {tag}")
        if channel.find("{http://www.w3.org/2005/Atom}link[@rel='self']") is None:
            problems.append("feed: no atom:link rel=self")
        for item in channel.findall("item"):
            for tag in ("title", "link", "guid", "pubDate", "description"):
                if not (item.findtext(tag) or "").strip():
                    problems.append(f"feed: item without {tag}")
            if not (item.findtext("link") or "").startswith(URL + "/"):
                problems.append(f"feed: link not absolute: {item.findtext('link')}")
            try:
                parsedate_to_datetime(item.findtext("pubDate"))
            except (TypeError, ValueError):
                problems.append(f"feed: bad pubDate {item.findtext('pubDate')}")
    start = ROOT / "start-here.html"
    if start.exists():
        rows = dict(re.findall(r'data-stage="([^"]+)" data-status="([^"]+)"', start.read_text(encoding="utf-8")))
        for s in PROJECTS["stages"]:
            if s["status"] in PENDING and str(s["stage"]) not in rows:
                continue  # Start here lists published stages only
            if rows.get(str(s["stage"])) != s["status"]:
                problems.append(f"start-here.html: stage {s['stage']} shows {rows.get(str(s['stage']))!r}, "
                                f"data/projects.json says {s['status']!r}")
    problems += tag_problems()
    stages_n, demos_n = stage_counts()
    for rel in COUNT_PAGES:
        page = ROOT / rel
        if page.exists():
            text = page.read_text(encoding="utf-8")
            text = re.sub(r'<ol class="stages( compact)?" data-stages>.*?</ol>', "", text, flags=re.S)
            said = {w.lower() for w in STAGES_RE.findall(text)}
            if said != {WORDS[stages_n]}:
                problems.append(f"{rel}: stage count says {sorted(said)}, data/projects.json has {WORDS[stages_n]}")
            said = {w.lower() for w in DEMOS_RE.findall(text)}
            if said and said != {WORDS[demos_n]}:
                problems.append(f"{rel}: live-demo count says {sorted(said)}, data/projects.json has {WORDS[demos_n]}")
    hidden = [s["url"] for s in DATA["sections"] if not s["published"]]
    texts = {"sitemap.xml": (ROOT / "sitemap.xml").read_text(encoding="utf-8"),
             "feed.xml": (ROOT / "feed.xml").read_text(encoding="utf-8")}
    for page in [*ROOT.glob("*.html"), *ROOT.glob("projects/*.html"), *ROOT.glob("notes/*.html")]:
        texts[page.relative_to(ROOT).as_posix()] = page.read_text(encoding="utf-8")
    for name, text in texts.items():
        for url in hidden:
            if re.search(rf'["/]{re.escape(url)}["#?]|{re.escape(URL)}/{re.escape(url)}', text):
                problems.append(f"{name}: links to unpublished {url}")
        if name.endswith(".html") and 'type="application/rss+xml"' not in text:
            problems.append(f"{name}: no RSS link in the head")
    return problems


def main(check: bool) -> int:
    if "--validate" in sys.argv:
        problems = validate()
        for p in problems:
            print(p)
        print("sitemap.xml and feed.xml valid" if not problems else f"{len(problems)} problem(s)")
        return 1 if problems else 0
    outputs = {ROOT / "sitemap.xml": sitemap(), ROOT / "feed.xml": feed()}
    for page in sorted([*ROOT.glob("*.html"), *ROOT.glob("projects/*.html"), *ROOT.glob("notes/*.html")]):
        outputs[page] = sync_page(page)
    stale = [p for p, text in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if check:
        for p in stale:
            print("out of date:", p.relative_to(ROOT).as_posix())
        print("site in sync" if not stale else "run: python scripts/site_sync.py")
        return 1 if stale else 0
    for p in stale:
        p.write_text(outputs[p], encoding="utf-8", newline="\n")
        print("updated", p.relative_to(ROOT).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
