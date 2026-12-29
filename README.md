# vamsialla.com

The portfolio of Vamsi Alla, Senior Software Engineer: experience, the project case studies, notes, and the life
around the work (Now, Life, Learning, Uses).
Live at **https://vamsialla.com**.

> The projects are **simulated**, and their companies, people and data are **made up (synthetic)**. A few projects also
> use public information, and say so on their page. No real clients, users or savings are claimed.

## Stack
Plain HTML, CSS and a small amount of JavaScript, served by GitHub Pages. No framework, no build step, no
dependencies at runtime. `.nojekyll` turns off Jekyll so `.well-known/` is served.

| Path | What it is |
|---|---|
| `index.html`, `about.html`, `experience.html`, `projects.html`, `contact.html`, `privacy.html` | Public pages (main nav) |
| `start-here.html` | Three short routes through the projects: for recruiters, engineers and business leaders |
| `now.html`, `learning.html`, `life.html`, `uses.html` | In the "More" menu and the footer |
| `words.html` | "Words used here": special terms in plain English (footer, and linked from every project page) |
| `projects/*.html` | One page per project (stages 4 and 5 share one). Keep the paths: old links lead here |
| `projects/index.html` | Forwards `/projects/` to `projects.html` |
| `notes.html`, `notes/*.html` | Notes: the list, and the posts (published, in the sitemap and the feed) |
| `feed.xml` | RSS 2.0 feed of the notes, linked from every page's `<head>` |
| `data/site.json` | **The one place to publish a section or a note**: title, URL, nav group (main, More, footer), `published`; also the closing box and the footer texts |
| `scripts/site_sync.py` | Rewrites the shared blocks in every page (menu, footer, closing box, project cards, page tops, counts), `sitemap.xml` and `feed.xml` from the two data files; `--check` and `--validate` run in CI |
| `404.html` | Not-found page (root-relative paths, because it's served for any missing URL) |
| `data/projects.json` | **The one place to change a project**: title, one line, problem, what I built, result, skills, status and links; the three projects that stand first, the routes on Start here, and the résumé's five |
| `assets/style.css`, `assets/site.js` | The only stylesheet and script |
| `assets/fonts/` | Newsreader 500 (regular, italic) and Public Sans, self-hosted latin subsets |
| `assets/img/` | WebP screenshots with PNG/JPG fallbacks and 800 px variants |
| `videos/` | Demo video, poster and captions (made by `scripts/record_demo.py` in hotel-ops-assistant) |
| `.well-known/security.txt`, `robots.txt`, `sitemap.xml`, `CNAME` | Site metadata; `CNAME` is exactly `vamsialla.com` |

## Publish a section or a note
1. Edit `data/site.json`: set `"published": true` (or add a note to `notes`).
2. Run `python scripts/site_sync.py`. Every page's nav, More menu, footer, Home cards, the sitemap and the feed update.
3. Commit; CI fails if a page is out of step with `data/site.json` or links to an unpublished section.

## Change or add a project
1. Edit the project in `data/projects.json`. A new one goes into `stages` and into the `order` of its first skill.
2. A new page needs the blocks `<!--s:case-head-->` and `<!--s:case-links-->`, and a line in `sitemap_extra` in
   `data/site.json`.
3. Run `python scripts/site_sync.py`. The cards, the page top, the counts and the routes change together.
4. `python scripts/site_sync.py --validate` fails if a project has no live link of its own, no video or no code link,
   or if a title, a card or an intro has a sentence of more than 20 words.

## How a project page is built
Simple on top, deep below: one line, a short plain intro, the buttons, the video, then "How it works" for readers who
want the details, the evidence with its sources, and the honest limits.

## Run it locally
```bash
python -m http.server 8000
```
Open http://localhost:8000. Analytics never count on localhost.

## Design tokens
All defined as custom properties at the top of `assets/style.css`.

| Token | Light | Dark |
|---|---|---|
| `--bg` | `#F7F4EE` | `#111613` |
| `--surface` | `#FFFFFF` | `#18201C` |
| `--ink` | `#1C1F1D` | `#ECE8E0` |
| `--muted` | `#5B625E` | `#A3ABA6` |
| `--primary` | `#1E4636` | `#8CC4A5` |
| `--line` | `#E3DDD2` | `#26302B` |
| `--brass-text` (small text) | `#7A5C22` | `#D4B26A` |
| `--brass-decor` (lines, large text) | `#94702C` | `#D4B26A` |

Type: Newsreader 500 for headings, Public Sans for body at 18px / 1.65, 68ch reading width. Spacing on an 8px
scale, 12px card radius, 8px button radius. Theme follows the system, with a toggle remembered in `localStorage`
and applied before first paint.

## Targets
- WCAG AA contrast for every text pair in both themes (ratios are noted at the top of the stylesheet), one h1 per
  page, skip link, visible focus, keyboard-usable menu, alt text, captions and a transcript for the video.
- Lighthouse (mobile) 95+ for Performance, Accessibility, Best Practices and SEO on the public pages.
- A Content-Security-Policy meta tag on every page allows only this site, the self-hosted fonts and GoatCounter.
  Any new external script or font must be added to the CSP; inline scripts are allowed only by hash.
- CI (`.github/workflows/site-checks.yml`): pages in step with `data/site.json`, a valid sitemap and feed, HTML
  validation and a link check on every push and pull request.

## Analytics
GoatCounter (site code `vamsialla`), cookie-free, on every public page except the 404 page. The RSS feed has no tracking. Nothing is counted on localhost or
`file://`, when the browser sends Do Not Track, or when `localStorage.skipgc` is set. To stop counting your own
visits, open `https://vamsialla.com/#toggle-goatcounter` once in each browser. Details on `privacy.html`.

## License
Code (HTML structure, CSS, JavaScript): MIT. Written content, the case study text, images, video and the resume:
© Vamsi Alla, all rights reserved.
