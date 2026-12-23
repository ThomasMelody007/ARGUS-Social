# ARGUS Social — Architecture (v0.3.0)

- **Desktop:** Python 3.12 and PySide6 Qt WebEngine. No Electron runtime or local HTTP server.
- **UI:** Existing React/Vite/Lucide interface compiled to dist/. The original CSS is unchanged.
- **Bridge:** A narrow Qt WebChannel dispatch method supports state, validated link addition/deletion, local simulation, JSON export, clear (native confirmation), and explicit external-link opening.
- **Security:** Custom secure local scheme serves only bundled dist files. Remote resource requests and arbitrary navigation are blocked. New windows and browser permissions are denied. The frontend CSP remains restrictive. HTTPS links are classified against supported platform domains and are opened only on user request in the normal system browser.
- **Data:** Python sqlite3 stores validated links, simulation totals and synthetic progression data. SQL uses parameters. Data lives outside the source/install folder in the user's Qt application-data location. The previous Electron profile is not automatically migrated.
- **Networking:** No social requests, credentials, bots, or live platform integrations. Simulations are generated without network access. Official read-only integrations remain future work, with explicit consent and supported APIs.
- **Build:** Node.js/Vite compile static assets at development/build time only; PyInstaller packages Python, Qt WebEngine and assets as a complete Windows x64 executable folder. A separate installer and single-file build are future work.

- **Link metadata:** Additive SQLite migration creates notes, tags and favorite columns without deleting existing rows. Canonical URL comparisons detect aliases without rewriting legacy records. JSON link import validates all records first, skips duplicates, and ignores simulations.
