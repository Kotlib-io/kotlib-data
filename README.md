<div align="center">

# ⌘ Kotlib Data

**Less searching. More building.**

A curated, bilingual, static API for Kotlin & Compose Multiplatform libraries.

[![API](https://img.shields.io/badge/API-v1-A78BFA)](API.md) [![JSON](https://img.shields.io/badge/format-JSON-70DCC0)](#api) [![License](https://img.shields.io/badge/license-MIT-aaa)](LICENSE)

[راهنمای فارسی](GUIDE.fa.md) · [API contract](API.md) · [Roadmap](ROADMAP.md) · [Roadmap workbook](planning/Kotlib-Roadmap.xlsx) · [Contributing](CONTRIBUTING.md)

</div>

## Overview

Kotlib Data is the content repository of Kotlib, a Kotlin library explorer. It provides public library metadata, installation coordinates, examples and curated collections in English and Persian. The consuming Compose app can cache the catalog using Room. There is no account, user database, runtime backend, or write API.

## Quick start

Requirements: Python 3.11+ and Git. From the repository root:

```bash
python -m venv .venv
# macOS / Linux / Git Bash:
source .venv/bin/activate
# Windows PowerShell (instead of the previous command):
# .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/validate.py
python scripts/build_catalog.py
python scripts/validate.py --output
python -m unittest discover -s tests -v
python -m http.server 8000 --directory docs
```

Open <http://localhost:8000/> or <http://localhost:8000/api/v1/manifest.json>. The development server is local only. Stop with Ctrl+C.

## API

Once deployed, replace `USERNAME` with your GitHub account or organization:

```text
https://USERNAME.github.io/kotlib-data/api/v1/
```

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `manifest.json` | App update metadata, schema version and content hash |
| GET | `catalog.json` | Categories and searchable library summaries |
| GET | `discover.json` | Curated home sections and collections |
| GET | `libraries/{id}.json` | Installation, overview, versions, examples, previews and alternatives |
| GET | `assets/logos/{filename}` | Versioned logo images |
| GET | `assets/previews/{filename}` | Versioned preview images |

Use the relative `detailPath`, `iconUrl`, and preview `url` returned by the API rather than constructing asset URLs. Paths are relative to `/api/v1/`. See [API.md](API.md) for sync, DTO and installation rules.

## Repository map

```text
content/             Human-edited source JSON and images
schemas/             Draft 2020-12 JSON Schemas
scripts/             Validate, build, and refresh upstream metadata
tests/               Offline regression tests
docs/                Public landing page and generated JSON
.github/workflows/   CI validation, Pages deployment, scheduled refresh
```

`docs/api/v1/` is generated, ignored by Git and rebuilt during deployment. The starter archive includes an offline snapshot for immediate inspection. Do not edit generated files; edit `content/` instead.

## Adding a library

Copy a similar source file under `content/libraries/`, change its ID and metadata, add original or appropriately licensed assets, and validate/build/test. A library may refer to an existing catalog entry by ID or an external alternative by URL. Every artifact version must be listed under that library's `versions` array. Read [CONTRIBUTING.md](CONTRIBUTING.md).

## Deployment

Create a public GitHub repository named `kotlib-data` and push these source files to `main`. In **Settings → Pages → Build and deployment → Source**, select **GitHub Actions**. Run **Actions → Deploy Kotlib API → Run workflow** on `main`. The deployment job will show the actual URL. No personal access token or custom secret is needed for the provided workflows.

The `update.yml` workflow requests a rebuild approximately every six hours. `update_metadata.py` reads GitHub stars and the latest GitHub release for configured repositories. It publishes updated stats in the deployment artifact without committing source changes. The workflow uploads `metadata-review` for maintainers. It does **not** automatically promote releases or claim Maven compatibility; maintainers verify artifacts and update source JSON. Upstream metadata failures are recorded in the review report and do not block valid deployments. Monorepo stars are not used for Room, DataStore or Compose Navigation.

## Starter content

Ktor 3.1.3, Coil 3.2.0, Koin 4.0.4, Room 2.7.2. These are pinned historical starter versions, not a claim that they are the latest versions today or mutually compatible. Kotlin examples are illustrative, not compiled; `testedVersion` is null. Platform lists and setup must be reviewed against upstream versions before production. Missing statistics or release timestamps are null, not invented. Lettermark icons and the Coil illustration are original placeholders, not official library logos/screenshots. Room 2.x does not support Web in this sample.

## Upstream references

- Ktor: https://ktor.io/docs/client-dependencies.html and https://ktor.io/docs/client-engines.html
- Coil: https://coil-kt.github.io/coil/getting_started/ and https://coil-kt.github.io/coil/faq/
- Koin: https://insert-koin.io/docs/4.0/support/releases/
- Room: https://developer.android.com/kotlin/multiplatform/room and https://developer.android.com/jetpack/androidx/releases/room
- GitHub Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## License

MIT for Kotlib's original code and original content (proposed default; confirm before publishing). Third-party library names, code and trademarks remain subject to their own licenses. Kotlib is an independent community project, not affiliated with JetBrains, Google, or upstream maintainers.

## App update check

Edit `content/app.json` after publishing a real app release. Set `appVersion`, a strictly increasing integer `appVersionCode`, and an HTTPS `appUpdateUrl`. Until configured, all three are null. Fetch the manifest on startup and compare version codes even if `dataVersion` is unchanged. Show an update action only for newer versions. The API does not install updates itself.

Logos are optional. Missing logos are returned as `null`; existing files in `content/assets/logos/<id>.png` (or webp/jpg/gif) are discovered automatically. Image previews still require real files.

