# ARGUS Social — Development Roadmap

## v0.1.0 — Foundation (merged)
- React/Vite interface and six workspace sections
- Four-platform URL recognition, local link library, synthetic simulation, charts and export
- Initial tests and documentation

## v0.2.0 — Windows desktop conversion

| Stage | Feature | Status |
| --- | --- | --- |
| 1 | Electron integration | Implemented |
| 2 | Native resizable app window | Implemented |
| 3 | INSTALL, RUN, BUILD, UPDATE scripts | Implemented |
| 4 | Application identity and branding | Implemented; custom EXE icon deferred |
| 5 | Local profile and persistent storage | Implemented; SQLite deferred |
| 6 | Installer and portable Windows x64 EXE targets | Configured; artifact verification pending |
| 7 | GitHub Actions Windows builds | Configured |
| 8 | Automated checks and documentation | Implemented; Windows smoke and manual acceptance pending |

## v0.2.1 — Python desktop conversion

| Stage | Feature | Status |
| --- | --- | --- |
| 1 | Python and PySide6 desktop host | Implemented |
| 2 | Preserve existing React UI and dark stylesheet | Implemented |
| 3 | Python link validation and synthetic simulations | Implemented |
| 4 | SQLite database and JSON export | Implemented |
| 5 | Windows BAT scripts and PyInstaller executable folder | Configured |
| 6 | Python/core tests and Qt desktop bridge smoke | Passed locally |
| 7 | Windows source and packaged smoke tests | Pending CI |
| 8 | Documentation and UI acceptance | Updated; Windows acceptance pending |

## v0.3.0 — Advanced link intelligence
| Stage | Feature | Status |
| --- | --- | --- |
| 1 | URL coverage, canonical links and duplicates | Implemented |
| 2 | Searchable saved link library | Implemented |
| 3 | Profile/video, platform and favourite filters | Implemented |
| 4 | SQLite notes, tags and favourites | Implemented |
| 5 | Validated JSON link import and export | Implemented |
| 6 | Migration, tests and UI polish | Tested locally; Windows verification pending |

Platform browse controls show locally saved links, not live platform dashboards. Richer analytics and platform dashboards remain planned.

## v0.4.0 — Analytics and reporting
- Time ranges, comparison charts and reports
- Clearly separate measured data from synthetic simulations

## v0.5.0 — Official platform integrations
- Review approved read-only APIs and OAuth scopes for all four platforms
- Secure backend/token management, opt-in linking, quotas and refresh controls

## v0.6.0 — Automation and scheduling
- Compliant approved content scheduling and report reminders
- Publishing approval and audit logs

## v0.7.0 — Database and advanced settings
- Backup import (including old Electron exports), storage retention and preferences

## v0.8.0 — Windows distribution improvements
- Installer and single-file portable packaging, custom icon, signing and update design

## v0.9.0 — Testing, performance and polish
- End-to-end tests, privacy documentation, accessibility and security review

## v1.0.0 — Stable desktop release
- Verified Windows installation, upgrade and distribution

## v2.0.0 — Optional web application
- Optional accounts and opt-in cloud synchronisation

No roadmap item promises fake public engagement or unauthorised APIs.
