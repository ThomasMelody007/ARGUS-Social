# ARGUS Social

**ARGUS Intelligence** · *Intelligence through observation.*

ARGUS Social is a Windows-first desktop application for organising TikTok, Instagram, YouTube and X profile/video links, visualising local analytics and simulating engagement with synthetic data.

> **v0.2.0:** Desktop conversion. The app does not send real likes, views or followers, scrape private information or connect to official platform APIs yet.

## Windows — source installation

1. Install [Node.js](https://nodejs.org/) 22 LTS or newer and [Git](https://git-scm.com/) (Git is only needed to clone/update).
2. Clone this repository or download and extract its ZIP.
3. Double-click **INSTALL.bat** and let it finish.
4. Double-click **RUN.bat** to open ARGUS Social in its own desktop window.

No browser or local web server is needed. The first dependency installation requires internet access.

| Script | Purpose |
| --- | --- |
| INSTALL.bat | Install locked dependencies |
| RUN.bat | Build the UI and launch Electron |
| BUILD.bat | Run unit tests and build Windows x64 installer + portable EXEs in release/ |
| UPDATE.bat | Fast-forward a clean main Git checkout and refresh locked dependencies |

## Standalone Windows packages

GitHub Actions builds Windows x64 packages and uploads them as a workflow artifact. Open the **Actions** tab, choose a successful Windows build and download the Windows executables artifact. Extract the ZIP, then run the portable EXE or use the NSIS installer. Node.js is not required for either packaged executable.

Development packages are unsigned; Windows may show an unknown publisher warning. Verify the repository and artifact provenance before opening. The portable EXE does not mean portable data: both desktop variants use the same local user profile.

## Developer commands

```sh
npm ci
npm test
npm run build
npm run smoke
npm run dist:win
```

The smoke test opens the built app in a hidden Electron window, checks dashboard rendering and local storage, then exits. Run it on a machine with a graphical desktop. The optional browser development preview remains available via `npm run dev`, but desktop is the primary product.

## Data and documentation

Links and simulations stay in the desktop app's local profile (Windows: %APPDATA%/ARGUS Social). The previous browser's data does not migrate automatically. Export a JSON backup from Settings. Import and SQLite are later roadmap items.

- [Changelog](CHANGELOG.md)
- [Roadmap](docs/ROADMAP.md)
- [Architecture and data handling](docs/ARCHITECTURE.md)

**Founder & Developer:** Thomas Melody · **Version:** 0.2.0

© 2026 ARGUS Intelligence.
