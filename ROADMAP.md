# Kotlib roadmap

Suggested roadmap for the data repository and consuming Compose Multiplatform app. Dates are intentionally not assigned; update statuses as tasks are completed. See the accompanying roadmap workbook for tracking.

## Phase 1 — Data foundation (v0.1)

- [x] Define schema and source layout, create four sample entries.
- [x] Generate catalog, discover, manifest and library details.
- [x] Validate cross-references, versions, assets and hashes; offline regression tests.
- [x] Add Pages CI/deploy/scheduled workflow definitions and contributor docs.
- [ ] Enable Pages in the real repo, run workflows, check public URLs.
- [ ] Review all starter versions, artifacts and platform matrices; compile examples.

## Phase 2 — KMP integration (v0.2)

- [ ] Configure Ktor client, DTOs and Room entities/DAOs; verify target compatibility.
- [ ] Implement manifest sync, transaction and offline error handling.
- [ ] Discover, Explore, category/platform/license filters and bilingual search.
- [ ] Details, version/artifact/source-set selector and Gradle Kotlin DSL/TOML export.
- [ ] Theme/language/reduced motion settings in Room; saved libraries and collections.

## Phase 3 — Curated content (v0.3)

- [ ] Expand to 30 reviewed libraries; review translations and accessibility.
- [ ] Add release-candidate checks against Maven metadata and target variants.
- [ ] Test examples in minimal KMP fixtures and record verified versions.
- [ ] Add setup recipes for KSP, plugins, engines and multi-dependency installs.
- [ ] Add UI/media previews and offline media caching.

## Phase 4 — Release & polish (v1.0)

- [ ] Test offline migrations, sync corruption, removed entries and stale details.
- [ ] Test Gradle/TOML output and keyboard shortcuts, RTL, adaptive layouts.
- [ ] Publish app, issue templates, public contribution guide and release notes.
- [ ] Monitor static hosting limits; plan immutable snapshots if needed.

## Later

Dependency stack export, compatibility checks with real toolchains, interactive previews, compare libraries, expanded platform coverage.
