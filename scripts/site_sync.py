"""Keep every page in step with the two data files. Standard library only.

    python scripts/site_sync.py             # rewrite the shared blocks, sitemap.xml and feed.xml
    python scripts/site_sync.py --check     # exit 1 if anything is out of date (used in CI)
    python scripts/site_sync.py --validate  # exit 1 if a link, a file, a count or a text breaks a rule (used in CI)

Shared blocks sit between markers like <!--s:nav--> ... <!--/s:nav--> in the HTML.

data/site.json      the sections (menu, footer), the notes list and the closing box on every page.
data/projects.json  every project: card texts, page title, one line, skills, status and links; plus the three
                    projects that stand first on Home, the three routes on Start here, and the résumé's five.

To add a project: add it to "stages" and to one skill's "order" in data/projects.json, write its page with the
case-head and case-links blocks, add the page to "sitemap_extra" in data/site.json, and run this script. The
counts ("32 projects") follow from the data.
"""

import html
import json
import re
import sys
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
PROJECTS = json.loads((ROOT / "data/projects.json").read_text(encoding="utf-8"))
URL = DATA["url"]
SECTIONS = [s for s in DATA["sections"] if s["published"]]
NOTES = sorted(DATA["notes"], key=lambda n: n["date"], reverse=True)
STAGES = {str(s["stage"]): s for s in PROJECTS["stages"]}
SKILLS = {s["id"]: s for s in PROJECTS["skills"]}
KINDS = {"app": "live app", "results": "results viewer", "server": "live tool server"}
RESUME = "assets/Vamsi-Alla-Resume.pdf"
WAKE = "Free hosting: an app that is asleep needs about 30 seconds. If it asks, click “wake up”."
WAKE_CARD = "Asleep? Give it about 30 seconds."
CHEVRON = ('<svg class="chev" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
           'stroke-width="2"><path d="m6 9 6 6 6-6"/></svg>')
# Pages that already are the invitation, or that a visitor sees only for a moment.
NO_TALK = {"contact.html", "404.html", "loyalty-demo.html", "projects/index.html"}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def month_year(iso: str) -> str:
    return date.fromisoformat(iso).strftime("%B %Y")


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


# ---------- menu, footer, closing box ----------
def link(root: str, s: dict, active: str | None) -> str:
    current = ' aria-current="page"' if s["id"] == active else ""
    return f'<a href="{root}{s["url"]}"{current}>{esc(s["title"])}</a>'


def nav(root: str, active: str | None) -> str:
    main = "".join(f"<li>{link(root, s, active)}</li>" for s in SECTIONS if s["nav"] == "main")
    more = [s for s in SECTIONS if s["nav"] == "more"]
    resume = (f'<li class="nav-resume"><a href="{root}{RESUME}" download="Vamsi-Alla-Resume.pdf">Résumé</a></li>') if active != "home" else ""  # Home has it in the hero
    if not more:
        return main + resume
    has_current = any(s["id"] == active for s in more)
    items = "".join(f"<li>{link(root, s, active)}</li>" for s in more)
    # One "More" label for both sizes: a menu button on wide screens, a plain heading above the open list on phones.
    return (f'{main}<li class="more{" current" if has_current else ""}">'
            f'<button class="more-btn" type="button" aria-expanded="false" aria-controls="more-menu">More{CHEVRON}</button>'
            f'<ul id="more-menu" class="more-menu">{items}</ul></li>{resume}')


def footer(root: str, active: str | None) -> str:
    pages = "".join(f'<li><a href="{root}{s["url"]}">{esc(s["title"])}</a></li>'
                    for s in SECTIONS if s["nav"] in ("more", "footer"))
    resume = f'<li><a href="{root}{RESUME}" download="Vamsi-Alla-Resume.pdf">Résumé</a></li>' if active != "home" else ""
    return (f'<p class="footer-line">{esc(DATA["footer_line"])}</p>'
            f'<ul class="footer-pages">{pages}</ul>'
            '<ul><li>© <span data-year>2026</span> Vamsi Alla</li>'
            f'<li><a href="mailto:{DATA["email"]}">Email</a></li>'
            f'<li><a href="{DATA["linkedin"]}" rel="noopener noreferrer">LinkedIn</a></li>'
            f'<li><a href="{DATA["github"]}" rel="noopener noreferrer">GitHub</a></li>'
            f'{resume}<li><a href="{URL}/feed.xml">RSS</a></li></ul>'
            f'<p>{esc(DATA["footer_note"])}</p>')


def talk(root: str) -> str:
    return ('<section class="band talk" aria-labelledby="talk-h"><div class="narrow">'
            f'<h2 id="talk-h">{esc(DATA["talk"])}</h2><div class="actions">'
            f'<a class="btn primary" href="mailto:{DATA["email"]}">Email me</a>'
            f'<a class="btn" href="{DATA["linkedin"]}" rel="noopener noreferrer">LinkedIn</a>'
            f'<a class="btn" href="{root}{RESUME}" download="Vamsi-Alla-Resume.pdf">Download résumé</a>'
            '</div></div></section>')


# ---------- notes ----------
def note_card(root: str, n: dict, heading: str = "h3") -> str:
    return (f'<li data-category="{esc(n["category"])}"><a class="card note-card" href="{root}{n["url"]}">'
            f'<span class="note-meta">{esc(n["category"])} · {month_year(n["date"])}</span>'
            f'<{heading}>{esc(n["title"])}</{heading}><p>{esc(n["subtitle"])}</p><span class="arrow-link">Read →</span></a></li>')


def latest_notes(root: str, limit: int = 2) -> str:
    """The newest notes on Home, in everyday words: home_title and home_subtitle win, and the category is left out."""
    return "".join(
        f'<li><a class="card note-card" href="{root}{n["url"]}"><span class="note-meta">{month_year(n["date"])}</span>'
        f'<h3>{esc(n.get("home_title", n["title"]))}</h3><p>{esc(n.get("home_subtitle", n["subtitle"]))}</p>'
        '<span class="arrow-link">Read →</span></a></li>' for n in NOTES[:limit])


def notes_list(root: str) -> str:
    return f'<ul class="note-list">{"".join(note_card(root, n, "h2") for n in NOTES)}</ul>'


# ---------- projects ----------
def anchor(root: str, l: dict, cls: str = "", text: str = "") -> str:
    outside = l["url"].startswith("http")
    href = l["url"] if outside or l["url"].startswith("#") else root + l["url"]
    css = f' class="{cls}"' if cls else ""
    rel = ' rel="noopener noreferrer"' if outside else ""
    return f'<a{css} href="{esc(href)}"{rel}>{esc(text or l["label"])}</a>'


def of_kind(s: dict, kind: str) -> dict:
    return next(l for l in s["links"] if l["kind"] == kind)


def stage_label(s: dict) -> str:
    return "Before stage 0" if s["stage"] == "PS" else f'Stage {s["stage"]}'


def tags(s: dict) -> str:
    skills = "".join(f'<span class="tag">{esc(SKILLS[k]["name"])}</span>' for k in s["skills"])
    return f'<span class="tag live">{esc(s["status"])} · {KINDS[s["kind"]]}</span>{skills}'


def project_card(root: str, s: dict, heading: str = "h3") -> str:
    """One glance: the problem, what I built, the result, the links. The same order on every card."""
    rows = "".join(f'<div><dt>{name}</dt><dd>{esc(s[key])}</dd></div>'
                   for name, key in (("Problem", "problem"), ("What I built", "built"), ("Result", "result")))
    case = {"label": "Read more", "url": s["page"]}
    links = anchor(root, of_kind(s, "live")) + anchor(root, case) + "".join(
        anchor(root, l) for l in s["links"] if l["kind"] in ("video", "code"))
    # Free hosting puts these pages to sleep; the note stands right under the button that opens them.
    sleeps = ".streamlit.app" in of_kind(s, "live")["url"] or "wake" in s
    live = anchor(root, of_kind(s, "live"))
    if sleeps:
        links = links.replace(live, f'<span class="live-link">{live}<small>{WAKE_CARD}</small></span>', 1)
    return (f'<li class="card project" data-skills="{" ".join(s["skills"])}">'
            f'<p class="project-label">{esc(stage_label(s))} · {esc(s["name"])}</p>'
            f'<{heading}><a href="{root}{s["page"]}">{esc(s["title"])}</a></{heading}>'
            f'<dl class="glance">{rows}</dl><p class="tags">{tags(s)}</p><div class="links">{links}</div></li>')


def project_groups(root: str) -> str:
    out = []
    for k in PROJECTS["skills"]:
        cards = "".join(project_card(root, STAGES[str(n)], "h4") for n in k["order"])
        out.append(f'<section class="skill-group" id="{k["id"]}" aria-labelledby="{k["id"]}-h">'
                   f'<h3 id="{k["id"]}-h">{esc(k["name"])}</h3><p class="skill-line">{esc(k["line"])}</p>'
                   f'<ul class="projects">{cards}</ul></section>')
    return "".join(out)


def skill_count(skill: str) -> int:
    return sum(skill in s["skills"] for s in PROJECTS["stages"])


def skill_filter(root: str) -> str:
    """Plain links: without JavaScript they jump to a heading, with it they filter the list."""
    chips = f'<li><a class="chip" href="#stages" data-skill="" aria-current="true">All {len(STAGES)}</a></li>'
    chips += "".join(f'<li><a class="chip" href="#{k["id"]}" data-skill="{k["id"]}">{esc(k["name"])} '
                     f'({skill_count(k["id"])})</a></li>' for k in PROJECTS["skills"])
    return f'<ul>{chips}</ul>'


def skill_doors(root: str) -> str:
    return "".join(f'<li><a class="card door" href="{root}projects.html#{k["id"]}"><strong>{esc(k["name"])}</strong>'
                   f'<span>{esc(k["line"])}</span><span class="arrow-link">{skill_count(k["id"])} projects →</span></a></li>'
                   for k in PROJECTS["skills"])


def standouts(root: str) -> str:
    out = []
    for x in PROJECTS["standouts"]:
        s = STAGES[str(x["stage"])]
        links = (anchor(root, of_kind(s, "live"), "btn primary") + anchor(root, {"label": "Read more", "url": s["page"]}, "btn")
                 + anchor(root, of_kind(s, "video"), "arrow-link"))
        out.append(f'<li class="card standout"><p class="project-label">{esc(x["name"])}</p>'
                   f'<h3>{esc(x["hook"])}</h3><p>{esc(x["result"])}</p><p class="small">{esc(x["note"])}</p>'
                   f'<p class="tags"><span class="tag live">{esc(s["status"])} · {KINDS[s["kind"]]}</span></p>'
                   f'<div class="actions">{links}</div></li>')
    return "".join(out)


def route(name: str):
    def block(root: str) -> str:
        items = []
        for x in PROJECTS["routes"][name]:
            s = STAGES[str(x["stage"])]
            items.append(f'<li><h3><a href="{root}{s["page"]}">{esc(s["title"])}</a></h3><p>{esc(x["why"])}</p>'
                         f'<div class="links">{anchor(root, of_kind(s, "live"))}{anchor(root, of_kind(s, "video"))}'
                         + (anchor(root, of_kind(s, "code")) if name == "engineer" else "") + "</div></li>")
        return f'<ol class="route">{"".join(items)}</ol>'
    return block


def resume_projects(root: str) -> str:
    return "".join(f'<li><a href="{root}{STAGES[str(n)]["page"]}">{esc(STAGES[str(n)]["name"])}</a>: '
                   f'{esc(STAGES[str(n)]["line"])}</li>' for n in PROJECTS["resume"])


# ---------- the top of a project page ----------
def page_info(rel: str) -> dict | None:
    """Label, title, line and stages of a project page. Two pages are special: one shows two stages, one is a guide."""
    if rel in PROJECTS["pages"]:
        info = PROJECTS["pages"][rel]
        return {**info, "stages": [STAGES[str(n)] for n in info["stages"]]}
    for s in PROJECTS["stages"]:
        if s["page"] == rel:
            return {"label": f'{stage_label(s)} · {s["name"]}', "title": s["title"], "line": s["line"], "stages": [s]}
    return None


def case_head(rel: str) -> str:
    p = page_info(rel)
    first = p["stages"][0]
    return (f'<span class="eyebrow">{esc(p["label"])}</span><h1>{esc(p["title"])}</h1>'
            f'<p class="case-line">{esc(p["line"])}</p><p class="tags">{tags(first)}</p>')


def case_links(rel: str) -> str:
    p = page_info(rel)
    several, seen, out = len(p["stages"]) > 1, set(), []
    rows = [(s, l) for kind in ("live", "video", "code", "more") for s in p["stages"] for l in s["links"] if l["kind"] == kind]
    for s, l in rows:
        url, text = l["url"], l["label"]
        if url == rel:  # the guide to a live tool server: its first button leads to the case study
            url, text = s["page"], "Read about the project"
        elif url.startswith(rel + "#"):
            url = url[len(rel):]
        elif l["kind"] == "video":  # the guide has no video of its own
            continue
        if url in seen:
            continue
        seen.add(url)
        if several and l["kind"] in ("live", "video", "code"):
            text += f', stage {s["stage"]}'
        if url.startswith("projects/"):
            url = url.removeprefix("projects/")
        elif not url.startswith(("http", "#")):
            url = "../" + url
        out.append(anchor("", {"label": text, "url": url}, "btn primary" if l["kind"] == "live" else "btn"))
    wake = p["stages"][0].get("wake", WAKE)
    return f'<div class="actions">{"".join(out)}</div><p class="small wake-note">{esc(wake)}</p>'


# ---------- counts ----------
def live_projects() -> int:
    """Projects with a live page of their own: a live link that no earlier project uses."""
    return len({of_kind(s, "live")["url"].rstrip("/") for s in PROJECTS["stages"]})


BLOCKS = {
    "nav": lambda root, active: nav(root, active),
    "footer": lambda root, active: footer(root, active),
    "talk": lambda root, active: talk(root),
    "latest-notes": lambda root, active: latest_notes(root),
    "notes-list": lambda root, active: notes_list(root),
    "standouts": lambda root, active: standouts(root),
    "skill-doors": lambda root, active: skill_doors(root),
    "skill-filter": lambda root, active: skill_filter(root),
    "project-groups": lambda root, active: project_groups(root),
    "resume-projects": lambda root, active: resume_projects(root),
    "route-recruiter": lambda root, active: route("recruiter")(root),
    "route-engineer": lambda root, active: route("engineer")(root),
    "route-leader": lambda root, active: route("leader")(root),
    "n-projects": lambda root, active: str(len(STAGES)),
}


def wrap(name: str, inner: str) -> str:
    return f"<!--s:{name}-->{inner}<!--/s:{name}-->"


def pages() -> list[Path]:
    return sorted([*ROOT.glob("*.html"), *ROOT.glob("projects/*.html"), *ROOT.glob("notes/*.html")])


def sync_page(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    root = "/" if rel == "404.html" else "../" * rel.count("/")
    active = section_of(rel)
    text = path.read_text(encoding="utf-8")
    for name, render in BLOCKS.items():
        text = re.sub(rf"<!--s:{name}-->.*?<!--/s:{name}-->", lambda m: wrap(name, render(root, active)), text, flags=re.S)
    for name, render_page in (("case-head", case_head), ("case-links", case_links)):
        text = re.sub(rf"<!--s:{name}-->.*?<!--/s:{name}-->", lambda m: wrap(name, render_page(rel)), text, flags=re.S)
    return text


# ---------- sitemap and feed ----------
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
    <description>Short write-ups on building software and AI: what worked, what didn't, and the numbers behind it.</description>
    <language>en-us</language>
    <lastBuildDate>{built}</lastBuildDate>
    <atom:link href="{URL}/feed.xml" rel="self" type="application/rss+xml"/>{items}
  </channel>
</rss>
"""


# ---------- checks ----------
MAX_WORDS = 20  # the plain English rule for titles, first lines, intros and cards


def long_sentences(text: str) -> list[str]:
    """Sentences over the limit. A dot inside a number or a file name does not end a sentence."""
    return [s for s in re.split(r"(?<=[.!?:;])\s+", html.unescape(re.sub(r"<[^>]+>", "", text)).strip())
            if len(s.split()) > MAX_WORDS]


def project_problems() -> list[str]:
    problems = []
    ordered = [str(n) for k in PROJECTS["skills"] for n in k["order"]]
    if sorted(ordered) != sorted(STAGES):
        problems.append("data/projects.json: every stage must stand in exactly one skill's order")
    for k in PROJECTS["skills"]:
        problems += [f"data/projects.json: stage {n} stands under {k['id']}, but its first skill is another one"
                     for n in k["order"] if STAGES[str(n)]["skills"][0] != k["id"]]
    if live_projects() != len(STAGES):
        problems.append("data/projects.json: two projects share one live link")
    videos = {l["url"] for s in STAGES.values() for l in s["links"] if l["kind"] == "video"}
    if len(videos) != len(STAGES):
        problems.append("data/projects.json: two projects share one video")
    for n, s in STAGES.items():
        where = f"data/projects.json: stage {n}"
        if s["kind"] not in KINDS:
            problems.append(f"{where}: unknown kind {s['kind']!r}")
        kinds = [l["kind"] for l in s["links"]]
        if kinds.count("live") != 1 or "video" not in kinds or "code" not in kinds:
            problems.append(f"{where}: needs one live link, a video and a code link, has {kinds}")
        for key in ("title", "line", "problem", "built", "result"):
            problems += [f"{where}: {key} has a sentence of more than {MAX_WORDS} words: {x}" for x in long_sentences(s[key])]
        rel = s["page"].split("#")[0]
        text = (ROOT / rel).read_text(encoding="utf-8")
        problems += [f"{rel}: no <!--s:{b}--> block" for b in ("case-head", "case-links") if f"<!--s:{b}-->" not in text]
    return problems


def page_problems() -> list[str]:
    problems = []
    n = len(STAGES)
    for path in pages():
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        if rel not in NO_TALK and "<!--s:talk-->" not in text:
            problems.append(f"{rel}: no closing box (<!--s:talk-->)")
        if 'type="application/rss+xml"' not in text:
            problems.append(f"{rel}: no RSS link in the head")
        for said in re.findall(r"\ball (\d+) of my projects\b", re.sub(r"<!--.*?-->", "", text)):
            if int(said) != n:
                problems.append(f"{rel}: says all {said} of my projects, data/projects.json has {n}")
        intro = re.search(r'<p class="case-intro">(.*?)</p>', text, re.S)
        if intro:
            problems += [f"{rel}: the intro has a sentence of more than {MAX_WORDS} words: {x}" for x in long_sentences(intro.group(1))]
    return problems


HOME_JARGON = r"\bevals?\b|LLM|harness|caching|synthetic|held-out"


def home_problems() -> list[str]:
    """Home is for readers from any field: no stage numbers without the one line that explains them, no jargon."""
    text = (ROOT / "index.html").read_text(encoding="utf-8")
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->", "", text[text.index("<main"):text.index("</main>")])))
    problems = [f"index.html: jargon {w!r}" for w in re.findall(HOME_JARGON, text, re.I)]
    if len(re.findall(r"\bStage \d+", text)) > 1:
        problems.append("index.html: a stage number outside the line that explains the numbers")
    for x in PROJECTS["standouts"]:
        problems += [f"data/projects.json: a standout has a sentence of more than {MAX_WORDS} words: {s}"
                     for key in ("name", "hook", "result", "note") for s in long_sentences(x[key])]
    return problems


def validate() -> list[str]:
    """Problems with sitemap.xml and feed.xml (well-formed XML, required RSS 2.0 fields, absolute URLs, every
    sitemap URL exists), unpublished sections that a page links to, and the project data and pages."""
    import xml.etree.ElementTree as ET
    from email.utils import parsedate_to_datetime

    problems = project_problems() + page_problems() + home_problems()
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
    hidden = [s["url"] for s in DATA["sections"] if not s["published"]]
    texts = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
             for p in [ROOT / "sitemap.xml", ROOT / "feed.xml", *pages()]}
    for name, text in texts.items():
        for url in hidden:
            if re.search(rf'["/]{re.escape(url)}["#?]|{re.escape(URL)}/{re.escape(url)}', text):
                problems.append(f"{name}: links to unpublished {url}")
    return problems


def main(check: bool) -> int:
    if "--validate" in sys.argv:
        problems = validate()
        for p in problems:
            print(p)
        print("the site's data, pages, sitemap and feed are valid" if not problems else f"{len(problems)} problem(s)")
        return 1 if problems else 0
    outputs = {ROOT / "sitemap.xml": sitemap(), ROOT / "feed.xml": feed()}
    for page in pages():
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
