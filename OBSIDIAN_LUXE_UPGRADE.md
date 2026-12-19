# AtlasMind — Obsidian Luxe upgrade

This directory is a complete source-code copy, with the new theme and layouts.
It does **not** contain private credentials, saved SQLite journeys, Git history
or the virtual environment. Keep those files in your existing local project.

## Apply to your existing project on Windows

1. Stop Streamlit (Ctrl+C). Check that your branch is `obsidian-luxe`.
2. Extract this ZIP into a temporary folder. Copy the files and folders **inside**
   that folder into your existing ATLASMIND project, accepting replacements.
   Do not delete your existing project, .git, .env, .venv or database files.
3. Verify that .env still contains your real keys and PUBLIC_DEMO=false for local use.
4. Run `python -m pip install -r requirements-dev.txt`.
5. Run `python -m pytest tests -v` and `python -m streamlit run app.py`.
6. Test the UI locally, then commit on the design branch, merge into main, and
   push to GitHub only when satisfied.

## What changed

- Obsidian, charcoal, emerald, champagne and ivory visual system.
- Serif editorial headings, soft glass panels, reduced decorative emojis.
- Compact dashboard: cinematic imagery, trip planning, curated escapes,
  active itinerary and budget, a date-aware schedule, and navigation shortcuts.
- Dynamic photography continues to use the existing Unsplash API and metadata
  cache. No per-destination images are bundled.
- The optional calendar start date is session-only and is reset for a new or
  restored itinerary. It does not influence forecast requests, itineraries or
  saved database records.
- Premium destination cards, itinerary, budget charts, weather chart,
  concierge, journeys and PDF travel guides.
- Removed the duplicate legacy homepage at the end of app.py.
- Public demo mode continues to block saved journey access and save/update
  actions. Do not expose your local database or API secrets.

Fonts depend on Google Fonts availability; local system fallback fonts are
provided. External photos depend on your key, API quota and search quality.
Maps continue to use OpenStreetMap rather than a paid dark tile provider.

## Verification

Original unit tests and additional calendar/background tests can run offline.
Live provider calls still require your credentials and network access.
