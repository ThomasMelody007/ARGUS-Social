# Changelog — ARGUS Social

All notable changes will be documented here, following [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) conventions. The project uses semantic versioning for releases.

## [Unreleased]

### Planned
- Advanced link intelligence, authorised platform integrations, analytics, database improvements and optional web/cloud support (see roadmap).

## [0.3.0] — 2026-12-23

### Added
- Stage 1: Improved URL coverage and duplicate detection across YouTube short/watch/live formats, Twitter/X aliases and supported mobile domains; TikTok photo posts recognised.
- Stage 2: Search saved URLs, platforms, link types, notes and tags.
- Stage 3: Profile/video-post filters, quick platform browsing and favourite filtering.
- Stage 4: Editable notes, comma-separated tags and persistent favourites backed by SQLite.
- Stage 5: Link-only JSON backup import with pre-validation, duplicate skipping and legacy export compatibility; existing simulation history stays unchanged.
- Stage 6: Safe additive migration of older SQLite databases, regression tests and desktop interaction smoke test.

### Notes
- Existing React dashboard and sidebar are retained; advanced controls appear in Links. No real platform engagement or live metric integration.
- Redirect-only short URLs still require a full profile or post URL; no automatic network resolution.
- Windows packaging and manual visual acceptance remain pending. Custom window icon deferred to branding polish.

## [0.2.1] — 2026-12-23

### Changed
- Replaced Electron with a Python/PySide6 Qt WebEngine desktop host at the user's request.
- Preserved the existing React layout, icons and original dark stylesheet. Node.js is used only to build the bundled UI.
- Python now validates social URLs, generates local-only synthetic engagement and stores results in SQLite.
- Added restricted Qt WebChannel bridge, local-only asset scheme and navigation controls; social links open in the default browser only after explicit user action.
- Replaced desktop run/build/update BAT files and Windows CI with Python/PyInstaller commands.
- Build output is a standalone executable folder; separate installer and single-file portable build are deferred.

### Verification
- Six Python core tests and five existing UI helper tests pass; React production build and local Qt desktop bridge smoke test pass.
- Windows packaged executable and visual acceptance remain pending.
- Previous Electron profile is untouched; automatic data migration is deferred.

## [0.2.0] — 2026-12-23

### Added
- Stage 1–2: Electron desktop runtime and native resizable window, reusing the existing React interface.
- Stage 3: INSTALL.bat, RUN.bat, BUILD.bat and UPDATE.bat with error handling and safe fast-forward updates.
- Stage 4: ARGUS Social product name, application ID and desktop version branding.
- Stage 5: Dedicated persistent desktop user profile and stable app origin; existing browser storage remains separate.
- Stage 6: Electron Builder Windows x64 NSIS installer and portable EXE targets.
- Stage 7: Windows GitHub Actions job for tests, desktop smoke test, packaging and downloadable artifacts.
- Stage 8: Desktop security tests, smoke-test mode, dependency lockfile, installation and architecture documentation.

### Changed
- Windows desktop is the primary product; web preview remains optional.
- Desktop renderer is sandboxed with no Node access, restrictive production CSP, denied permissions and restricted external social links.
- Engagement simulation remains synthetic and local; no official API integration is enabled.

### Notes
- Desktop EXE packages are unsigned. Windows packaging and manual user acceptance are verified separately from source-level tests.
- SQLite, browser-data migration and custom Windows executable artwork are deferred.

## [0.1.0] — 2026-12-23

### Added
- Rebranded app as **ARGUS Social**, developed by ARGUS Intelligence.
- React + Vite application skeleton and responsive dark dashboard.
- Dashboard, Links, Simulator, Analytics, Activity and Settings sections.
- TikTok, Instagram, YouTube and X HTTPS profile/video URL recognition.
- Local link saving, platform filtering and removal.
- Synthetic views/likes/followers simulator and growth graph with history.
- JSON export and browser data-clearing controls.
- Initial README, architecture notes, roadmap, and unit tests.

### Notes
- Simulation runs locally; no artificial likes, followers or views are sent to actual social services.
- Live analytics are not connected yet. Counts on the dashboard are simulations, not measured activity.
