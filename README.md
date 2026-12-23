# ARGUS Social

**ARGUS Intelligence** · *Intelligence through observation.*

Windows-first social link workspace, local synthetic analytics and engagement simulation for TikTok, Instagram, YouTube and X.

## v0.3.0 — Advanced link intelligence

Search the saved link library, filter profiles/posts by platform, add notes and tags, and mark favourites. Import saved links from an ARGUS JSON backup; duplicates are skipped, invalid files are rejected before writing, and simulated history is not imported. Previous Electron exports can be used to import links only. No live API request is made.

## Python desktop

ARGUS Social now uses **Python 3.12, PySide6, Qt WebEngine and SQLite**, like the Python-first ARGUS desktop projects. The existing React UI and CSS remain intact: the Python Qt window displays the bundled interface, and Python handles persistence and simulation via a restricted local bridge. Electron is no longer used. No local web server is required.

Node.js is needed only when building the React interface from source — not to run the built app.

## Windows source installation

1. Install Python 3.12 (with Windows launcher) and Node.js 22 LTS. Git is optional for ZIP users.
2. Clone this repository or extract its ZIP.
3. Double-click **INSTALL.bat**. It creates a Python virtual environment, installs dependencies and builds the interface.
4. Double-click **RUN.bat**. The application starts directly via Python.

| Script | Purpose |
| --- | --- |
| INSTALL.bat | Set up Python dependencies and compile the existing UI |
| RUN.bat | Launch the native Python-hosted window |
| BUILD.bat | Test and package the app into release/ARGUS-Social/ |
| UPDATE.bat | Fast-forward clean main Git checkout and reinstall dependencies |

## Windows executable

GitHub Actions builds a self-contained PyInstaller folder with ARGUS-Social.exe. Download the Windows artifact, extract the entire folder and double-click the EXE. No separate Python or Node.js installation is needed. Packages are unsigned; a separate installer and single-file portable build are deferred.

## Data

The Python app stores its workspace in SQLite under the current user's ARGUS Intelligence / ARGUS Social local application data directory. Previous Electron data is separate and remains untouched; automatic profile migration is not implemented (link-only JSON import is available). Export JSON from Settings before moving versions if needed.

The app does not send real likes, views or followers. It does not connect to live social APIs or collect account credentials.

## Development

```
python -m unittest discover -s tests -v
npm test
npm run build
python run.py --smoke-test
```

See [changelog](CHANGELOG.md), [roadmap](docs/ROADMAP.md) and [architecture](docs/ARCHITECTURE.md).

**Founder & Developer:** Thomas Melody · **Version:** 0.2.1

© 2026 ARGUS Intelligence.
