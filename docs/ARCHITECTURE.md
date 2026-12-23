# ARGUS Social — Architecture

## Current stack (v0.1.0)

- **UI:** React 18 with Vite 6; Lucide icons; custom responsive CSS.
- **Routing:** client-side section state; no browser history routes in v0.1.0.
- **Link parsing:** `src/platforms.js` validates HTTPS domains and recognises common public profile/video paths. This is a heuristic, not live link verification.
- **Simulation:** `src/simulation.js` generates deterministic, synthetic progression data. It never performs network engagement operations.
- **Persistence:** browser localStorage key `argus-social-v1`. No backend or identity service.
- **Testing:** Vitest unit tests for link classification and simulation inputs.

## Data model

`links[]`: `id`, `url`, `platform`, `kind` (`video` or `profile`), `createdAt`.

`simulations[]`: `id`, `views`, `likes`, `followers`, `series[]`, `createdAt`.

**Important:** simulation totals aggregate independent test runs, *not* observed social engagement. All dates are stored as ISO timestamps. These local records may be deleted by browser storage policies.

## Future API approach

Add server-side OAuth and official platform APIs, only with valid permissions and scopes. Store secrets only on the backend, never in frontend environment variables. Use rate limiting, provider error handling, token revocation and opt-in account linking. Capabilities vary by platform and approved API access; do not imply public follower or view counts are universally obtainable. Provide clear separation between measured data and synthetic simulations.

## Trust boundaries

Untrusted URLs must not be fetched server-side without SSRF protections; v0.1.0 performs parsing only. Treat platform data as untrusted. No passwords, cookies or authentication tokens are collected. Never send automated engagement, evade rate limits, or solicit fake followers.
