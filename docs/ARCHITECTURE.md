# ARGUS Social — Architecture

## Current stack (v0.2.0)

- **UI:** React 18 with Vite 6; Lucide icons; custom responsive CSS.
- **Routing:** client-side section state; no browser history routes.
- **Link parsing:** `src/platforms.js` validates HTTPS domains and recognises common public profile/video paths. This is a heuristic, not live link verification.
- **Simulation:** `src/simulation.js` generates deterministic, synthetic progression data. It never performs network engagement operations.
- **Persistence:** Electron Chromium localStorage key `argus-social-v1`. No backend or identity service.
- **Testing:** Vitest unit tests for link classification and simulation inputs.

## Data model

`links[]`: `id`, `url`, `platform`, `kind` (`video` or `profile`), `createdAt`.

`simulations[]`: `id`, `views`, `likes`, `followers`, `series[]`, `createdAt`.

**Important:** simulation totals aggregate independent test runs, *not* observed social engagement. All dates are stored as ISO timestamps. These local records may be deleted by browser storage policies.

## Future API approach

Add server-side OAuth and official platform APIs, only with valid permissions and scopes. Store secrets only on the backend, never in frontend environment variables. Use rate limiting, provider error handling, token revocation and opt-in account linking. Capabilities vary by platform and approved API access; do not imply public follower or view counts are universally obtainable. Provide clear separation between measured data and synthetic simulations.

## Trust boundaries

Untrusted URLs must not be fetched server-side without SSRF protections; the app performs parsing only. Treat platform data as untrusted. No passwords, cookies or authentication tokens are collected. Never send automated engagement, evade rate limits, or solicit fake followers.

## Desktop runtime

Electron loads the compiled Vite assets from the secure standard origin `argus://workspace` (no web server). The custom protocol only resolves paths within the bundled dist folder. BrowserWindow runs with sandbox and context isolation enabled and Node integration disabled. User permissions and webviews are denied. External HTTPS social links open in the system browser via an allowlist. Production assets include a restrictive Content Security Policy.

The desktop profile is explicitly named ARGUS Social and shared by source/installer/portable variants for the current OS user. The smoke test uses a separate profile. Previous web-browser storage is not automatically migrated. No backend or platform tokens are collected.

Electron Builder packages the renderer and Electron main process into unsigned Windows x64 NSIS and portable targets. GitHub Actions verifies the unit tests, production build, desktop smoke test and package generation; artifacts are uploaded without publishing releases.
