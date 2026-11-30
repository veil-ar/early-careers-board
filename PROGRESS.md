# Early Careers Board (listings site)

**Goal:** public site listing UK summer internships + spring weeks, refreshed automatically.

## Done (29 Nov 2026)
- `build_data.py`: exports public columns only from ../internship-tracker/Internship_Tracker_v3.xlsx to data/listings.json (151 listings; 404 links dropped; personal status/notes never exported).
- `index.html`: static page (search, 8 filters, closing-soonest strip, eligibility + deadline per row). No dependencies, no external fonts or trackers.
- Checked: JS syntax OK, data logic OK. NOT checked: visual/phone-width/contrast/Lighthouse (sandbox can't serve a port; Chrome can't open file://).

## Next
1. User previews: `cd ~/claude-workspace/listings-site && python3 -m http.server 8765`, open localhost:8765.
2. Discovery: only 7 listings have dates and 5 of those are past. Add sources (Greenhouse/Lever JSON boards, Adzuna/Reed APIs w/ env-var keys, curated spring-week lists). No LinkedIn scraping.
3. Scheduled refresh (daily agent or GitHub Action) -> rebuild listings.json -> deploy.
4. Self-hosted display font (Fontshare, needs download approval), cookie-free so no banner needed.
5. Host: Cloudflare Pages or Vercel free tier (needs user account/approval to publish).

## Open decisions
- Domain/name; whether to add email alerts (needs privacy policy + unsubscribe).

## 29 Nov 2026 (later): discovery
- `discover.py` reads public Greenhouse + Lever feeds (curl, no keys) for the boards in data/companies.json (95 candidates, 49 exist). Keeps UK intern/placement/spring titles -> data/discovered.json (22 postings: Stripe, Figma, Databricks, Deliveroo, Graphcore x9, Virtu x2, Point72, Palantir x6).
- `build_data.py` merges them; a company with live postings replaces its generic tracker rows.
- Refresh: `python3 discover.py && python3 build_data.py` (needs network to boards-api.greenhouse.io and api.lever.co).
- Next: more company slugs (find via careers pages), spring-week sources (many banks use Workday/own ATS, not covered), daily schedule + deploy (needs repo/hosting approval).

## 30 Nov 2026: internship sourcing
- vanshb03/Summer2027-Internships checked: 0 UK roles among 2,487 active postings (US-only). NOT integrated. SimplifyJobs has no licence (do not republish data). speedyapply has no UK rows.
- data/manual.json: hand-verified entries from official pages (Optiver FutureFocus Quants 2027 UK intake, closes 6 Dec 2026, graduating 2029 only; Jane Street SEE and INSIGHT London, no deadline/year stated). build_data.py merges it.
- index.html: added "Hide later-year-only" filter (31 of 173 rows).
- Not adopted: pqthangv/AutoInternshipClaude (README asks to edit settings.json autoMode; tracker + tailored CVs already exist).
