# Kotlib API v1 — consumer contract

## Request order

1. Load Room immediately. Fetch `manifest.json` when stale or on explicit refresh. Treat `schemaVersion` as an integer, and `dataVersion` as an opaque **String**, not a number.
2. If the stored hash differs, fetch `catalog.json` and `discover.json`. Accept only if both `dataVersion` values match the manifest. On a mismatch retry with backoff; otherwise keep the last valid Room snapshot.
3. Validate responses and use one Room transaction for summaries, categories, discover and sync metadata. Do not delete user bookmarks, collections or settings; mark removed entries unavailable.
4. Fetch details lazily via `detailPath`. Accept only if the detail `id` and `revision` equal the selected card `id` and `detailRevision`. When saving an item for offline use, download the details and needed media; preserve stale detail on network failure, but label it as stale.
5. Save `dataVersion` only after successful transaction. The first launch offline may use a bundled snapshot or show an offline state. Never treat a network exception as an empty catalog.

## Types

- `schemaVersion`: Int (1). Breaking changes must introduce a new API path, e.g. `/api/v2/`.
- `dataVersion`, `detailRevision`, `revision`: 64-character SHA-256 lowercase hex strings; compare for equality only. Generated automatically; no manual bump required. Hashes change on meaningful content changes (including stats observation timestamps); `manifest.updatedAt` itself is not part of the hash.
- `updatedAt`: ISO-8601 UTC nullable for a library (pinned version publication time if known); non-null for manifest (build time). `metadataUpdatedAt`: last stats observation, nullable. Sort null release dates last or hide the recent section if none are known.
- `stars`: nullable Long; do not present unknown as zero. `latestStableVersion`: latest **curated** stable version, not necessarily latest upstream release.
- `LocalizedText`: `{ "en": "Required", "fa": "Optional or null" }`; use English fallback. UI strings live in Compose Resources. Dependency coordinates, source sets, library names and code stay LTR in RTL UI.
- `platforms`: Android, iOS, JVM, JS, Wasm, Linux, macOS, tvOS, watchOS represented by lowercase IDs. Library platform support is not the same as support of each artifact or of the Kotlib app itself.
- `isOfficial`: publisher-maintained designation; not proof of endorsement or safety. No blanket verification claims in UI.
- `detailPath` and asset paths: resolve relative to base API URL, not to the detail file URL. Asset paths include content hashes for cache invalidation; old images may disappear after deployment, so keep local cached copies if needed.

## Endpoints

| File | Schema | Consumer behavior |
| --- | --- | --- |
| `manifest.json` | `manifest.schema.json` | Check compatibility and refresh |
| `catalog.json` | `catalog.schema.json` | Search, filter, cards, categories |
| `discover.json` | `discover-output.schema.json` | Ordered `sections`, curated `collections` |
| `libraries/{id}.json` | `detail.schema.json` | Details, installation, examples and previews |

`content/libraries/*.json` follows `library.schema.json` and contains both card and detail fields. It is not the same as the published detail schema. Source discover and categories have their own schemas. See actual sample files for complete shapes.

## Installation generator

1. Select an artifact, then filter versions to `availableVersions` and source sets to `sourceSets`. `platforms` refers to that artifact, not every target of the library. Reconcile selection against the actual project targets, Kotlin/Gradle versions and target-specific setup.
2. For `implementation` or `api`, generate the appropriate Gradle dependency configuration. Example inside a KMP module:

```kotlin
kotlin {
    sourceSets {
        commonMain.dependencies {
            implementation("io.ktor:ktor-client-core:3.1.3")
        }
        androidMain.dependencies {
            implementation("io.ktor:ktor-client-okhttp:3.1.3")
        }
    }
}
```

3. Use artifact `repository` and the installation `repositories` list to show `mavenCentral()` / `google()` requirements. Version catalog example:

```toml
[versions]
ktor = "3.1.3"
[libraries]
ktor-client-core = { module = "io.ktor:ktor-client-core", version.ref = "ktor" }
```

Then use `implementation(libs.ktor.client.core)` in the appropriate source set. Keep alias conflicts in mind when exporting a combined stack.

4. `configuration: "ksp"` is **not** an implementation dependency. Generate target-specific top-level `dependencies { add("kspIosArm64", ...) }` for concrete targets configured by the user; do not generate `kspIosMain` from the source-set label. `plugins` with null version require toolchain-specific choice. Room also needs a SQLite driver and schema configuration; its starter entry intentionally provides instructions rather than a full one-click recipe. Do not generate compiler dependencies in source-set implementation blocks.
5. `configurationSteps` should appear near the copy button. Required artifacts listed on examples can be offered as a group, but do not claim the snippet has been compiled when `testedVersion` is null.

## Discover and previews

`spotlight` uses title/subtitle/style and an allowlisted action. `featured_library` has one ID; `library_list` is curated; `recently_updated` sorts known publication times up to `limit`. Public collections are content; local collections are not uploaded. Unknown section types should be skipped by the app when it can safely parse them.

`previews.type`: `image` = static original illustration; `mock_response` = simulated response, not a real HTTP call; `interactive` = app-defined allowlisted `demoId` (not arbitrary downloaded code). Unknown preview types should be ignored safely.

## Minimal Kotlin client DTOs

```kotlin
@Serializable
data class ManifestDto(
    val schemaVersion: Int,
    val dataVersion: String,
    val updatedAt: String,
    val libraryCount: Int,
    val files: ManifestFilesDto,
    val supportedLanguages: List<String>,
    val defaultLanguage: String,
    val appVersion: String? = null,
    val appVersionCode: Long? = null,
    val appUpdateUrl: String? = null
)
@Serializable
data class ManifestFilesDto(val catalog: String, val discover: String)
@Serializable
data class LocalizedTextDto(val en: String, val fa: String? = null)
```

Configure `Json { ignoreUnknownKeys = true }` for additive fields, Ktor `expectSuccess = true`, reasonable request timeouts and retry/backoff for transient errors. Use the complete schemas to implement remaining DTOs. Treat all JSON, URLs, and code as untrusted display data; do not execute downloaded code. No API keys in the KMP app.

## Room notes

Cache searchable card columns (including normalized bilingual text), cross-reference category/platform IDs, and store detail JSON with revision. `sync_metadata.dataVersion`, `libraries.detailRevision`, `library_details.revision` are **String**. The user settings singleton stores language, theme, reduced motion and offline preference separately from public data. For Android/iOS/Desktop, select a compatible Room toolchain; if targeting Web, choose and test a web-compatible database implementation independently. UI observes Room flows; GitHub writes happen only in maintenance/CI, never from clients.

## Consistency limits

GitHub Pages is static hosting; it has no API-side search, pagination, auth or uptime guarantee. A mixed-generation fetch can occur during deployment/cache propagation; compare revision and hash fields and retain old data on mismatch. The current starter uses stable endpoint paths rather than retaining immutable release snapshots. A future release can add immutable snapshots and HTTP conditional requests if needed.

## App update and optional logos

Compare remote appVersionCode against the installed build code on every startup, independently of dataVersion. A null release disables the update prompt. Open only a trusted HTTPS release URL when a newer build is available. The catalog iconUrl is null if no logo exists.
