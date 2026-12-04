# Portfolio audit, December 2026

Scope: the site (vamsialla.com, repo `vamsialladev.github.io`) and every portfolio repo, stages PS and 0–13, public
and private. Read-only first (Phase 1), then safe fixes as small PRs (Phase 2). Done 2026-12-03/04 by Claude Code for
the owner. $0: no model calls, no Cloud Run, billing or secret changes, nothing deleted.

Every row below was checked by a script or by hand against the live site, GitHub's API or a fresh clone of the repo.
"Fix" names the PR that closed the gap; "Owner" means it needs a decision only the owner can make (section 8).

## 1. Site

| # | Check | Result | Evidence | Fix |
|---|---|---|---|---|
| 1.1 | Every stage (PS, 0–13) has a card on Home and Projects | ✅ pass | `data/projects.json`: 15 stages, rendered by `assets/site.js` and `site_sync.py` | |
| 1.2 | Status is right (Live = a working link was loaded; Published = case study and code, no app) | ✅ pass | 12 Live, 3 Published; all 9 live links loaded headless (section 5) | |
| 1.3 | Every card links a case study and its GitHub repo | ✅ pass | all 15 have both | |
| 1.4 | Video link where a video exists | ✅ pass | 13 case studies have a video; Stage 12 has none, and its card doesn't claim one | |
| 1.5 | Published / Last updated dates on every case study | ❌ fail → fixed | stages 9–13 had them; PS and 0–8 had none (and JSON-LD `dateModified` up to seven weeks stale) | #40 |
| 1.6 | Link-preview image (1200×630) on every case study | ✅ pass | every `og:image` file exists | |
| 1.7 | Meta and social descriptions don't overclaim | ✅ pass | all 14 say "simulated" and name the result honestly; "twelve of them live" on Projects matches the 12 Live cards; titles say Senior Software Engineer, FDE only as "Open to" | |
| 1.8 | No broken links (lychee) | ✅ pass | main, run 47233621322: 1,439 links, 0 errors (internal must pass; external warn) | |
| 1.9 | Lighthouse in CI, mobile, median of 5, on Home, Projects and every case study | ❌ fail → fixed | CI measured only 4 pages (Home, Projects, stages 10 and 13); all 4 scored 100/100/100/100 live. After #38 CI measures Home, Projects, Start here and all 15 case-study pages: live medians 100/100/100/100 on all 17 live pages (2026-12-04; Start here measured locally before it went live: 100/100/81/100, the 81 is the local server) | #38 (merged) |
| 1.10 | Accessibility (axe) clean | ⚠️ not in CI → fixed | no axe job existed; new browser check: 124/124 page checks, 0 violations (31 pages × 375/1280 px × light/dark); on the live site after the merges, 128/128 (32 pages, Start here included) | #38 (merged) |
| 1.11 | Works at 375 px | ✅ pass | 0 pages with horizontal scroll at 375 px; Start here screenshots reviewed | #38 adds it to CI |
| 1.12 | Same wording for "simulated hotel group" and "synthetic data" | ✅ pass | every case study's note and the site footer | |
| 1.13 | Same wording for "AI-narrated" | ❌ fail → fixed | two captions: "My own-voice recording will replace the generated narration." (PS, 0–8) vs "AI-narrated screen recording (an AI voice, Kokoro) with captions · …" (9–13) | #40 |
| 1.14 | Same wording for "AI-assisted" | ❌ fail → fixed | only Stage 9 disclosed that an AI coding assistant wrote much of the code; now every case study does | #40 |
| 1.15 | No console or CSP errors | ✅ pass | browser check, every page, light and dark | #38 |
| 1.16 | Now page current (monthly rule) | ❌ fail | "Last updated October 2026"; its Building paragraph says "Next: hosting the last three", which is done | Owner (personal page) |
| 1.17 | Open site PR | ⚠️ | #5 (one-page résumé) open since 2026-10-25, waiting for the owner's review | Owner |

## 2. Recruiter "Start here" path

| # | Check | Result | Fix |
|---|---|---|---|
| 2.1 | A one-page overview from Home that explains every stage in about 60 seconds | ❌ missing → built | #39 (merged): `start-here.html`, live at vamsialla.com/start-here.html; linked from Home, Projects and the GitHub profile README (vamsialladev #3, merged) |
| 2.2 | The strongest case studies first | built | First pick (decided while the owner was away): stages 10, 9 and 1. Owner's order (2026-12-04): Stage 9 (product), Stage 11 (platform decision), Stage 13 (leadership), then Stage 10 (honest negative result) |
| 2.3 | Reachable from Home | built | Home hero link and the Recruiters card; top of Projects |
| 2.4 | Statuses can't drift | built | `site_sync.py --validate` fails if Start here disagrees with `data/projects.json` |

Gaps noted, not fixed: Home's "Start here" cards still point hiring managers and engineers at Stage 1 only; the
Experience page doesn't link the engagement. Both are fine as they are; Start here now covers the overview.

## 3. Repos

Pass/fail on `main` as of 2026-12-03 (GitHub API plus a full clone of every public repo). This table is the
snapshot before the owner's decisions. Branch protection, Dependabot alerts, open PRs and merged branches changed on
2026-12-04 (section 8).

| Repo | Stage | README | LICENSE | SECURITY | CHANGELOG | ARCHITECTURE | ADR index | Docker | Interview notes | CI on main | Branch protection | Secrets | Dependabot | Open PRs (> 30 days) | Merged branches left |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vamsialladev.github.io | site | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | n/a | ❌ | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ❌ → #38, alerts off | 1 (1) | 35 |
| fde-account-research-agent | PS | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ → #14 | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 5 (2) | 5 |
| hotel-ai-discovery | 0 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | n/a | ✅ | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts off | 8 (7) | 0 |
| hotel-ops-assistant | 1, 4 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ → #19 | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 10 (10) | 2 |
| guest-request-agent | 2, 4 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ → #28 | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 10 (5) | 1 |
| eval-harness | 3 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ → #23 | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 9 (5) | 2 |
| hotel-ai-handoff | 5 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | n/a | ❌ → #13 | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 6 (4) | 1 |
| resort-activities-concierge | 6 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ → #14 | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 6 (6) | 5 |
| hotel-tools-mcp | 7 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ → #13 | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts off | 5 (4) | 6 |
| hotel-ops-analytics-agent | 8 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ → #14 | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts off | 5 (3) | 6 |
| loyalty-support-modernization | 9 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ green | ✅ 8 required | ✅ scanning + push protection, gitleaks | config ✅, alerts off | 10 (0) | 90 |
| points-posting-investigator | 10 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ green | ✅ 6 required | ✅ scanning + push protection, gitleaks | config ❌, alerts off | 0 (0) | 8 |
| stage11-draft-serving-public | 11 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 0 (0) | 4 |
| stage12-ai-platform-public | 12 | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 0 (0) | 2 |
| stage13-ai-strategy-public | 13 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | n/a | ❌ | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ❌, alerts on (0 open) | 0 (0) | 0 |
| hotel-ai-platform | shared | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 6 (3) | 0 |
| agent-protocols-lab | lab | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ green | ❌ none | ✅ scanning + push protection, gitleaks | config ✅, alerts on (0 open) | 6 (4) | 0 |
| streamlit-keep-awake | tool | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | n/a | ❌ | ✅ green | ❌ none | ✅ scanning + push protection | config ❌, alerts off | 3 (3) | 1 |
| vamsialladev (profile) | profile | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | n/a | ❌ | ⚠️ no CI | ❌ none | ✅ scanning + push protection | config ❌, alerts off | 1 (1) | 1 |
| points-posting-heldout | 10 (private) | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | n/a | ❌ | ✅ green | n/a (private, free plan) | ✅ gitleaks | config ❌, alerts off | 0 (0) | 0 |
| stage11-draft-serving | 11 (private) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ green | n/a (private, free plan) | ✅ gitleaks | config ✅, alerts off | 0 (0) | 20 |
| stage12-ai-platform | 12 (private) | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ green | n/a (private, free plan) | ✅ gitleaks | config ✅, alerts off | 0 (0) | 2 |
| stage13-ai-strategy | 13 (private) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | n/a | ❌ | ✅ green | n/a (private, free plan) | ✅ gitleaks | config ❌, alerts off | 0 (0) | 4 |
| video-kit | tool (private) | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | n/a | ❌ | ✅ green | n/a (private, free plan) | ✅ gitleaks | config ❌, alerts off | 0 (0) | 0 |
| python-fluency-drills | private | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | n/a | ❌ | ✅ green | n/a (private, free plan) | ✅ gitleaks | config ❌, alerts off | 0 (0) | 0 |

Notes:
- "❌ → #n" means the gap was found here and fixed by that PR in the same repo; all of them were merged on green on
  2026-12-04.
- The standard files apply to the stage repos. The site, the profile README and the private tools (keep-awake,
  video-kit, the held-out store, the drills) are outside that standard; their ❌ are listed, not counted as gaps.
- Docker "n/a" = a documents-only or tooling repo with nothing to run as a service.
- Stages 11–13 publish a public snapshot from a private repo (`export_public.py` / `refresh_public.py` and a public
  guard in CI). A doc added straight to the public repo would be overwritten by the next refresh, so their gaps go
  to the private repo first (section 8).
- READMEs: every stage README opens with the one-line value, the simulated-engagement and synthetic-data note, a
  demo video slot or link, how to run it and its limitations. Stage 12's README has the slot but no video, which is
  correct: there is none.
- **CI:** green on `main` in all 24 repos with CI. Every repo's most recent runs on `main` passed.
- **Branch protection:** only stages 9 and 10 protect `main` with required checks. Private repos can't on the free
  plan. Turning it on for the other public repos is a settings change (section 8).
- **Secrets:** all 19 public repos have secret scanning with push protection; 21 of 25 repos run gitleaks (missing:
  keep-awake and the profile, which hold no code that reads secrets). 0 open secret-scanning alerts.
- **Dependabot:** config missing in Stage 10 and Stage 13 public; alerts are off in 8 public repos. 0 open alerts
  where they are on.

### 3.1 Open PRs older than 30 days (58)

Two groups, both from Run 4 (2026-10-24/27) and never merged:
- **Run 4 feature and standards PRs (22; owner's "MERGE" pending since October):** hotel-ops-assistant #11, #12, #13;
  guest-request-agent #12, #13, #14, #15; eval-harness #9, #10, #11; hotel-ai-handoff #3, #4; hotel-ai-discovery #4,
  #5, #6; hotel-ai-platform #4; agent-protocols-lab #5; streamlit-keep-awake #2, #3, #4; vamsialladev #2; site #5.
  Several change live apps, so merging redeploys them.
- **Dependabot (36):** mostly pytest, ruff, pip-audit and action bumps; also anthropic 1.x → 2.x in stages 1 and 3,
  pypdf, a2a-sdk, uvicorn 0.54 (breaks acp-sdk in the lab: don't merge, per the October notes).

On 2026-12-04 the owner decided what to do with both groups (section 8).

### 3.2 Merged branches still on GitHub (as of 2026-12-03; deleted 2026-12-04, section 8)

| Repo | Count | Branches |
|---|---|---|
| vamsialladev.github.io | 35 | `ci/lighthouse`, `docs/ps-steps-lines`, `docs/stage9-safe-ai-caching`, `docs/stage9-whats-next`, `draft/stage11-case-study`, `draft/stage12-case-study`, `draft/stage13-case-study`, `feat/ai-narrated-videos`, `feat/case-study-gaps`, `feat/case-study-sections`, `feat/final-pass`, `feat/full-journey`, `feat/home-concierge`, `feat/mcp-connect`, `feat/ps-live`, `feat/stage10-case-study`, `feat/stage10-live`, `feat/stage11-live-explorer`, `feat/stage11-polish`, `feat/stage13-polish`, `feat/stage6-live`, `feat/stage7-real-output`, `feat/stage7-video`, `feat/stage8-live`, `feat/stage9-clean-take`, `feat/stage9-polish`, `feat/stage9-wake-states`, `fix/projects-cards-stage9-11`, `fix/readme-video-slot-design-at-scale`, `fix/site-review`, `fix/stage6-final-results`, `fix/stage8-final-results`, `fix/stage9-wrapup`, `fix/wake-page-503`, `fix/wake-page-paused`. Also `feat/live-links` (no merged PR) |
| fde-account-research-agent | 5 | `chore/github-standards`, `docs/demo-video`, `docs/readme-test-count`, `feat/guardrails-tracing`, `fix/example-steps-tab` |
| hotel-ops-assistant | 2 | `feat/multi-turn-chat`, `fix/readme-video-slot-design-at-scale` |
| guest-request-agent | 1 | `fix/readme-video-slot-design-at-scale` |
| eval-harness | 2 | `feat/register-stage-9`, `fix/readme-video-slot-design-at-scale` |
| hotel-ai-handoff | 1 | `fix/readme-video-slot-design-at-scale`; also `docs/trace-runbook` (no PR yet) |
| resort-activities-concierge | 5 | `chore/github-standards`, `docs/ai-narrated-demo`, `docs/readme-live-link`, `feat/guardrails-tracing`, `feat/protocols` |
| hotel-tools-mcp | 6 | `chore/github-standards`, `docs/ai-narrated-demo`, `feat/guardrails-tracing`, `feat/public-endpoint`, `feat/root-page`, `feat/web-demo` |
| hotel-ops-analytics-agent | 6 | `chore/github-standards`, `docs/demo-video`, `feat/checklist-a-g`, `feat/guardrails-tracing`, `feat/protocols`, `fix/dollar-signs` |
| loyalty-support-modernization | 90 | every milestone branch from M7 to M17 (`feat/m*`, `docs/m*`, `ci/m*`, `fix/*`, `bench/*`, `build/*`) |
| points-posting-investigator | 8 | `closeout/explorer-live`, `closeout/explorer-wrap`, `closeout/stage10`, `closeout/video`, `docs/branch-cleanup`, `fix/architecture-case`; `m3/phase7-sanity-check-and-freeze` and `m3/rules-baseline` are **kept on purpose** (cited in PRs #21 and #44) |
| stage11-draft-serving-public | 4 | `docs/demo-video`, `docs/live-explorer-link`, `feat/serving-explorer`, `fix/explorer-metric-wrap` |
| stage12-ai-platform-public | 2 | `refresh/c4245f3`, `refresh/e57794a` |
| streamlit-keep-awake | 1 | `chore/actions-node24` |
| vamsialladev | 1 | `docs/stages-0-7-8` |
| stage11-draft-serving (private) | 20 | milestone, handoff and results branches (`m2/*`, `feat/m5-*`, `feat/m6*`, `fix/m6*`, `docs/handoff-*` and others) |
| stage12-ai-platform (private) | 2 | `fix/seal-refuses-placeholder`, `test/planted-bug-proofs` |
| stage13-ai-strategy (private) | 4 | `docs/briefing-video`, `docs/handoff-after-polish`, `docs/stage13-published-log`, `feat/check-stops-first-failure` |

Three site branches are checked out in local worktrees of other sessions (`feat/stage13-polish`,
`feat/stage9-clean-take`, `fix/wake-page-paused`); delete those worktrees first if the branches go.

## 4. Honesty

| # | Check | Result | Evidence | Fix |
|---|---|---|---|---|
| 4.1 | Every number on every case study traces to a public file (at least 10 per page) | ⚠️ mostly | A script matched each number on each case study against the files on `main` of its public repo: 396 of 406 automatically. Hand checks: PS business-case range comes from `scripts/business_case.py --scenarios`; Stage 11's $0.0017671 is `cost_per_case_usd` in `results/compare/a-vs-b-heldout.json` and "18 of 20" is the pre-registered 90% of 20; Stage 12's $0.019 is 18,633 micro-dollars per 1,000 in `results/live/run-20261129T233332Z.json`. Stage 0's page has only two such numbers (its result is documents, not metrics) | |
| 4.2 | Numbers with no public source | ❌ 5 found → labelled | Stage 6 browser timings (7.9 s, 18.1 s cold start, 12.3 s), Stage 8 browser timings (p50 4.28 s, p95 5.47 s) and Stage 8's "$0.15 per eval run" exist only in the private build log | #40 says so on the page |
| 4.3 | Test counts current | ❌ 5 stale → fixed | stages 1, 2, 3, 8 and 13 gave release-time counts (307, 237, 87, 49, 89); CI on `main` runs 431, 291, 104, 95 and 94 | #40 links the CI runs |
| 4.4 | Simulated, mock and projected figures labelled | ✅ pass | every case study's note; every business case is headed "(projection)"; Stage 9's demo says "mock AI" on the card, the wake page and the demo banner | |
| 4.5 | Sealed or private data never in public repos (full history) | ✅ pass | Every private file whose path looks sealed, held-out, owner-only or a working note was hashed and looked up in every commit of the matching public repo. Stage 10: 0 of 73 private held-out files in public history. Stage 11: 0 sealed case files (`eval/sealed/…`) in public history; matches are aggregate result summaries and the guard scripts, which are meant to be public. Stage 12: the matches are dev cases, the seal hashes, scripts and tests, all published on purpose; the owner safety set is a template only. Stage 13: 0. Each public repo also runs gitleaks over its full history in CI | |
| 4.6 | Stage 11 public history includes `docs/session-handoff.md` and `docs/spend.md` | ⚠️ note | in the first public snapshot commit `b208411`; working notes with spend figures, no secrets. Stage 12 chose to keep that file private | Owner |

## 5. Live demos (2026-12-04, headless Chromium, no sign-in, nothing typed)

| Stage | Demo | State on arrival | Ready after | Result |
|---|---|---|---|---|
| PS | fde-account-research-agent.streamlit.app | asleep, woken | 35.7 s | ✅ |
| 1 | hotel-ops-assistant.streamlit.app | awake | 7.0 s | ✅ |
| 2 | guest-request-agent.streamlit.app | awake | 7.1 s | ✅ |
| 3 | eval-harness.streamlit.app | awake | 6.9 s | ✅ |
| 6 | resort-activities-concierge.streamlit.app | asleep, woken | 35.8 s | ✅ |
| 8 | hotel-ops-analytics-agent.streamlit.app | asleep, woken | 34.3 s | ✅ |
| 9 | vamsialla.com/loyalty-demo.html → Cloud Run | wake page | 16.0 s to the demo's sign-in page | ✅ no console errors |
| 10 | points-posting-explorer.streamlit.app | awake | 7.3 s | ✅ |
| 11 | stage11-serving-explorer.streamlit.app | awake | 7.0 s | ✅ |

All load or wake within 60 s. The keep-awake workflow visits only stages 1–3 (its last run found all three asleep and
woke them), so PS, 6 and 8 sleep between visits and take about 35 s. Stage 7's MCP endpoint wasn't part of this
check.

## 6. Keys and costs

Kept out of this public file on purpose: Stage 12 already decided that key expiry, account limits and billing notes
stay private (`stage12-ai-platform` `docs/public-repo-plan.md`, decision 2). The inventory (names and dates only,
never values) is in the owner's private notes, outside every repo. GitHub Actions secrets across all 25 repos: one
(`HEALTH_DATABASE_URL` in hotel-ai-handoff).

## 7. Pending items (already public on the case studies)

- Stage 12: the owner's independent safety set, then the live gate for the model plus guardrails.
- Stage 9: real AI in the public demo is built and off (`DEMO_REAL_AI`); not approved.
- Hosting: the Stage 9 demo's hosting after the free trial (owner decision; details private).

## 8. Owner decisions

Listed in the owner's private report with a recommendation each: key deletions, branch deletions, the October PRs
and Dependabot PRs, branch protection and Dependabot alerts on the public repos, the hosting decision, the Stage 12
safety set, the Now page, the Start here picks and the AI-assisted wording.

**Carried out on 2026-12-04, on the owner's answers:**

- **Merged branches:** 208 deleted across 23 repos. Each was logged first with its tip commit, so any can be restored.
  Kept: Stage 10's `m3/phase7-sanity-check-and-freeze` and `m3/rules-baseline` (cited in its PRs), and every branch
  with an open PR.
- **October Run-4 PRs (22):** closed with a short note. Their branches are kept, so any can be reopened.
- **Dependabot:** 46 tool bumps merged (tests, lint, audit, SBOM, Playwright, Actions, uv). Each was merged only when
  every check was green and the PR included the current `main`. uvicorn 0.54 in agent-protocols-lab was closed with
  the reason (it breaks acp-sdk). Left open on purpose: every anthropic bump (1.x → 2.x in stages 1, 2 and 3, to go
  with a future eval re-run) and runtime libraries (streamlit, pypdf, sqlglot, a2a-sdk and others), which need their
  own test pass.
- **Branch protection:** turned on for the 12 public stage repos that lacked it, set up like Stage 10's: the CI checks
  that run on every PR are required and must be up to date, admins included, with no force-push or deletion.
- **Dependabot alerts:** turned on in the 8 public repos where they were off.
- **Keep-awake:** streamlit-keep-awake #5 now visits all eight live Streamlit apps (PS, 1, 2, 3, 6, 8 and the Stage
  10 and 11 explorers). First run: all eight awake.
- **Start here:** leads with stages 9, 11 and 13 (product, platform decision, leadership), then 10.
- **Now page:** a December draft is in a draft PR for the owner to rewrite. It isn't published.
- **Not decided yet:** keys (the owner handles them), the Stage 12 safety set, Stage 9 real AI and hosting, Stage 10's
  Dependabot config, Stage 11's public history, Stage 13's public Dependabot, a site SECURITY.md.

## 9. Decided while the owner was away

| Decision | Why | Easy to undo |
|---|---|---|
| Start here picks stages 10, 9 and 1 (replaced by the owner on 2026-12-04 with 9, 11, 13, then 10) | the three with the strongest evidence of judgment: a pre-registered negative result, a production-shaped system with a measured decision, a live app tested like a first-time visitor | one section in `start-here.html` |
| The AI-assisted sentence: "Built AI-assisted: an AI coding assistant (Claude Code) wrote much of the code, tests and documents under my direction; I made the decisions." | shorter than Stage 9's and true of every stage | one sentence per case study |
| One narration caption for every video | the newer wording says "AI-narrated" first; the voice name is kept where it was given | one line per case study |
| Old test counts kept beside the new ones | the case studies describe a release; both numbers are true | |
| Keys and billing kept out of this public file | Stage 12's earlier owner decision | |
| Interview notes (`docs/INTERVIEW_NOTES.md`) added to the eight public stage repos that had none and aren't exported from a private repo or under their own process (Stage 9); each cited path checked on `main` | the brief lists interview notes per repo; stages 9 and 11–13 go through their own repos' process | one file per repo |
| Stage 6 README's first screen now leads with the final run (43/45, $0.76; resort-activities-concierge #15) | its results table and the case study already quoted the final run; the first run stays beside it | two table cells |
| Nothing merged or closed in other repos' October PRs | they change live apps; "MERGE" was never given | |

## 10. Method and reproducibility

Scripts used (kept outside the repo, read-only): a GitHub API pass over all 25 repos (files on `main`, check runs,
protection, rulesets, PRs, branches, alerts); a full clone of every public repo; a number tracer (each number on a
case study against `git grep` on `main`); a sealed-data scan (blob hashes of sensitive private files against every
object in public history); a headless browser pass over the live demos. The site checks themselves now live in CI
(`scripts/browser_check.py`, `.github/workflows/lighthouse.yml`).
