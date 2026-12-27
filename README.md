# vamsialla.com

The portfolio of Vamsi Alla, Senior Software Engineer: experience, the project case studies, notes, and the life
around the work (Now, Life, Learning, Uses).
Live at **https://vamsialla.com**.

> Every project is a stage of one **simulated client engagement** for a fictional hotel group, and the data is
> **synthetic**. The one exception is the pre-sales research agent, which reads real public web pages about real
> companies. No real clients, users or savings are claimed.

## Stack
Plain HTML, CSS and a small amount of JavaScript, served by GitHub Pages. No framework, no build step, no
dependencies at runtime. `.nojekyll` turns off Jekyll so `.well-known/` is served.

| Path | What it is |
|---|---|
| `index.html`, `about.html`, `experience.html`, `projects.html`, `contact.html`, `privacy.html` | Public pages (main nav) |
| `now.html`, `life.html`, `learning.html`, `uses.html` | Brand pages, in the "More" menu and the footer |
| `projects/hotel-ops-assistant.html` | Case study (keep the path: old links redirect here) |
| `notes.html`, `notes/*.html` | Notes: list with category filter chips, and posts (published, in the sitemap and the feed) |
| `feed.xml` | RSS 2.0 feed of the notes, linked from every page's `<head>` |
| `data/site.json` | **The one place to publish a section**: title, URL, nav group (main, More, footer), `published`, Home card, and the notes list |
| `scripts/site_sync.py` | Rewrites the shared blocks in every page (nav, More menu, footer pages, Home cards, latest notes, notes list), `sitemap.xml` and `feed.xml` from `data/site.json`; `--check` and `--validate` run in CI |
| `404.html` | Not-found page (root-relative paths, because it's served for any missing URL) |
| `data/projects.json` | The five engagement stages; the one place to change a project's status |
| `assets/style.css`, `assets/site.js` | The only stylesheet and script |
| `assets/fonts/` | Newsreader 500 (regular, italic) and Public Sans, self-hosted latin subsets |
| `assets/img/` | WebP screenshots with PNG/JPG fallbacks and 800 px variants |
| `videos/` | Demo video, poster and captions (made by `scripts/record_demo.py` in hotel-ops-assistant) |
| `.well-known/security.txt`, `robots.txt`, `sitemap.xml`, `CNAME` | Site metadata; `CNAME` is exactly `vamsialla.com` |

## Publish a section or a note
1. Edit `data/site.json`: set `"published": true` (or add a note to `notes`).
2. Run `python scripts/site_sync.py`. Every page's nav, More menu, footer, Home cards, the sitemap and the feed update.
3. Commit; CI fails if a page is out of step with `data/site.json` or links to an unpublished section.

## Fill in a stage's links
A stage with `"targets"` in `data/projects.json` has its links in that one place: Results Explorer, video and
GitHub. While a target is empty, its button leads to a note on the stage's page and is marked "link after
go-live".

1. Put the address in `explorer` or `github`. For the video, add `videos/<name>.mp4`, `.vtt` and
   `-poster.webp`, and set `length`. When the explorer is live, change `"status"` from `"Next"` to `"Live demo"`.
2. Run `python scripts/site_sync.py`. The card, the page and `links` change together,
   and so does the last sentence of `delivers`.
3. `python scripts/site_sync.py --validate` fails if a video file or a generated part of a page is missing.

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
