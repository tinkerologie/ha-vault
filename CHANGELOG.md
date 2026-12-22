# Changelog

All notable changes to this project will be documented in this file.

The changelog uses date sections in `YYYY.MM.DD` format.

## [Unreleased]

### Added

- Home Assistant Quality Scale definition (`quality_scale.yaml`) aligned with the declared Gold tier and `strings.json` synced with `translations/en.json` using key references for shared flow labels. [#144](https://github.com/tinkerologie/ha-vault/issues/144)
- Frontend lifecycle cleanup (`async_unregister_frontend` / `remove_extra_js_url`) when the last Vault config entry unloads, with automatic re-registration on setup/reload and full unit and integration test coverage. [#144](https://github.com/tinkerologie/ha-vault/issues/144)

### Changed

- Required explicit `config_entry` in `VaultDataUpdateCoordinator.__init__` to match Home Assistant 2027.1+ coordinator typing. [#144](https://github.com/tinkerologie/ha-vault/issues/144)
- Pinned `pytest-homeassistant[bluetooth]` (and Core package constraints in `script/setup/bootstrap`) in the test harness so Home Assistant `2026.12.x` CI environments do not pull incompatible `habluetooth>=10.0`. [#144](https://github.com/tinkerologie/ha-vault/issues/144)

## [2026.12.0] - 2026-12-18

### Added

- Home Assistant Marketplace connectivity metadata (`"connectivity": ["network"]`) in `manifest.json` and `schemas/json/manifest_schema.json`. [#141](https://github.com/tinkerologie/ha-vault/issues/141)
- Canonical Vault glossary and source-linked architecture decisions, replacing stale template architecture guidance.
- Configure engineering agent skills with GitHub issue tracking, canonical triage labels, and glossary/ADR guidance in `docs/agents/`.

### Changed

- **Home Assistant 2026.12.x modernization**: Raised minimum Home Assistant version in `hacs.json` to `2026.12.0`, updated `pyproject.toml` to Python `>=3.14.2`, migrated all schemas from `voluptuous` to `probatio` (with `probatio.Secret` on API keys and restore passphrases), and pinned the test harness (`script/.lib/ha-test-harness.sh`) and Hassfest validator (`script/hassfest`) to Home Assistant Core `2026.12.2`. [#141](https://github.com/tinkerologie/ha-vault/issues/141)
- **Coordinator logging & concurrency optimization**: `VaultDataUpdateCoordinator` now raises `UpdateFailedUnreachable` on connection errors (logging unreachable servers once at `INFO` level per Quality Scale `log-when-unavailable`), receives `config_entry` explicitly, and fetches independent Vault API endpoints, per-job history/restore points, next runs, and discovery data concurrently via `asyncio.gather`. [#141](https://github.com/tinkerologie/ha-vault/issues/141)
- **Modern config entry and entity lifecycle hooks**: `async_setup_entry` and `async_unload_entry` now return `None` using `async_unload_platforms_or_raise`; `VaultJobProgressSensor` and `VaultJobEventEntity` implement `async_entity_id_changed` to opt in to in-place `entity_id` renames; `frontend.py` imports `StaticPathConfig` from `homeassistant.components.http`; redundant centrally translated abort keys and unused config flow step stubs were removed from `translations/en.json`. [#141](https://github.com/tinkerologie/ha-vault/issues/141)
- Correct the setup, configuration, and automation guides. Add ASD-STE100 Issue 9 guidance for contributors.

### Fixed

- **Security & resource hardening**:
  - `VaultApiClient` and `VaultWebSocketClient` now manage `aiohttp` HTTP responses and WebSocket connections via `async with` context managers to prevent connection leaks, validate host/port inputs (supporting bracketed IPv6), and bound error/debug log payloads.
  - Zeroconf discovery now always requires explicit user confirmation (`zeroconf_confirm` with `flow_title` placeholders) instead of auto-creating a config entry without approval.
  - Config flow API key fields now use password selectors (`TextSelectorType.PASSWORD`), and Reconfigure no longer pre-fills the stored API key in form defaults while preserving the existing key when left blank.
  - Expanded diagnostics `TO_REDACT` keys to cover additional credential and notification token keys in dynamic settings.
  - Replaced production `assert` in `vault.run_backup` with an explicit `ServiceValidationError`, ensured WebSocket cleanup if platform setup fails, validated `http:`/`https:` schemes on dashboard card external links, and passed `config_entry_id` on fallback `vault.run_backup` card calls. [#141](https://github.com/tinkerologie/ha-vault/issues/141)

## [2026.11.0] - 2026-11-05

### Added

- Releases ship the integration as `vault.zip`, so HACS and the Home Assistant Marketplace install the release asset and show how often the latest release was downloaded. `hacs.json` sets `zip_release` and `filename`. `script/build_release_zip.py` packages the files Git tracks under `custom_components/vault/` at the zip root, reproducibly, checks that `manifest.json` matches the tag and that the files the integration needs are present, and writes `SHA256SUMS`. The release workflow builds the zip, attests its build provenance, uploads it with `SHA256SUMS` and `CHANGELOG.md` to a draft release, then publishes and verifies the release. Pull requests build the zip twice and check the bytes match. The README explains how to install from the zip and verify it. [#92](https://github.com/tinkerologie/ha-vault/issues/92)
- Early warning for Home Assistant changes: the weekly `HA Next` workflow runs an import check of every module, the tests and Hassfest against the newest Home Assistant on PyPI (betas included) and against Core's `dev` branch, and keeps one `ha-next` issue per channel open while it fails. The weekly `HA Dev Blog` workflow opens an issue for each developer blog post that deprecates or removes code the integration uses. [#93](https://github.com/tinkerologie/ha-vault/issues/93)
- Sensors for the dashboard cards and automations: **Next backup** and a per-job **Next run** (from Vault's schedule), **Protected items** and **Unprotected items** (counted like Vault's dashboard, including items no job covers), and **Destinations in use** (destinations enabled jobs have backed up to, with media types and remote destinations). The job status sensor is now an enum with translated states, a `restoring` state, and `enabled`/`schedule` attributes. A `vault/entity_map` websocket command tells the cards which entities belong to which server, job and destination. [#95](https://github.com/tinkerologie/ha-vault/issues/95) [#96](https://github.com/tinkerologie/ha-vault/issues/96)
- The integration declares its Marketplace category (`computers_network`).

### Changed

- Tests cover the test harness scripts (which `pytest-homeassistant` to install and when `script/test` reinstalls Home Assistant) and the cards' entity-map cache. [#107](https://github.com/tinkerologie/ha-vault/issues/107)
- Vault no longer creates repair issues for open anomalies or unhealthy storage destinations, and its "confirm to dismiss" repair flow is removed. Home Assistant reserves Repairs for problems the user can fix there; anomalies and storage health are still reported by the open anomalies sensor, each job's Problem binary sensor, the storage health sensors and the dashboard cards.
- The all-in-one card is now a compact summary: one status, what needs attention first, open anomalies, progress only while something runs, and the last and next backup, with a link to the Vault UI. [#98](https://github.com/tinkerologie/ha-vault/issues/98)
- Cards use Home Assistant's semantic colour tokens and follow the user's theme, including a custom primary colour, in light and dark mode; all card text meets 4.5:1 contrast. [#99](https://github.com/tinkerologie/ha-vault/issues/99)
- Card actions: Run backup asks for confirmation in Home Assistant's dialog and shows failures in the card, Restore is now "Open in Vault", entity-backed values open more-info, and buttons have comfortable touch targets. [#100](https://github.com/tinkerologie/ha-vault/issues/100)
- Cards use Home Assistant's built-in form editor with a Vault device selector, start with a working configuration, and show a live preview in the card picker. [#101](https://github.com/tinkerologie/ha-vault/issues/101)
- Card text can be translated, dates, numbers and states follow the user's language and format settings, cards find their entities through the integration instead of parsing entity IDs and names, and unrelated state changes no longer re-render them. [#102](https://github.com/tinkerologie/ha-vault/issues/102)
- Cards are accessible: titles are headings, bars and gauges are named meters and progress bars, icons are hidden from assistive technology, controls have a visible focus ring, and animation stops under reduced motion. [#103](https://github.com/tinkerologie/ha-vault/issues/103)
- Tests fail on deprecated use by the integration in the current Home Assistant: deprecation warnings raised from `custom_components.vault`, and deprecations Home Assistant logs about `vault`. Tests now run on Home Assistant 2026.11.0 with Home Assistant's official `pytest-homeassistant` plugin instead of the retired `pytest-homeassistant-custom-component`, which has no release for 2026.11. `script/hassfest` validates with the same Core release in an isolated environment, including the validator package Core 2026.11 moved to `packages/hassfest`. [#93](https://github.com/tinkerologie/ha-vault/issues/93)
- Pull requests get path labels and at most one type label, `bug` or `enhancement`, from the shared tinkerologie PR labeler. Dependabot pull requests whose largest update is a patch or minor version merge automatically once the checks and commit statuses on their head commit have finished without a failure (a Codecov check that is still pending is not waited for; a Codecov failure blocks); majors, and pull requests with open review threads, stay for review.
- Dependabot also updates the frontend's npm dependencies (`frontend/`).
- Release workflows hardened (least-privilege job permissions, no expressions in shell scripts, no persisted checkout credentials, no dependency caches); scheduled workflows run on Australia/Brisbane time. Relicensed from MIT to the Apache License 2.0; NOTICE retains the MIT notice for earlier releases.
- Workflow layout tidied after the release hardening (no behaviour change): blank-line layout restored in `ci.yml`, `copilot-setup-steps.yml`, `release.yml`.
- Tinkerologie-Bot governance report updated to v1.4.3: an older run can no longer post a stale report after a newer run passed. Workflow formatting tidied.
- Repository standardised to the tinkerologie layout (STANDARDS.md in tinkerologie/.github): workflows renamed to the standard set (CI, Validate, Release, PR Governance, ...), every action pinned to a commit SHA, shared Dependabot, `.editorconfig`, `.gitattributes` and `CODEOWNERS` files, and organization-wide labels and community files.
- Tinkerologie-Bot's comment is now a readable "Pull request checklist": each problem is a numbered heading with plain-English guidance and its items listed underneath, and report updates for a pull request are serialised, so an older run can never overwrite a newer one.
- Contribution governance: issues without a `bug` or `enhancement` label are labeled automatically when their type can be determined (issues labeled `question`, `duplicate`, `invalid`, `wontfix`, or `no-type` are skipped), so CodeRabbit can plan them. Pull requests that conflict with the default branch are labeled, and their authors are notified in a comment. Stale issues and pull requests are labeled after 14 days without activity and closed 30 days later. PR governance now re-validates a human-authored, non-draft PR when a bot such as CodeRabbit edits its description, instead of skipping the check and reporting a pass, only maintainers with write access may use `None` instead of linking an issue, and a link to an issue that does not exist now fails the check.
- Tinkerologie-Bot now posts one comment on pull requests that fail PR governance, listing every problem to fix, and updates it once they are fixed. PR governance runs from the default branch's workflow (`pull_request_target`), so a pull request cannot change its own check.
- Test dependencies no longer pin `syrupy` separately; Home Assistant's test plugin pins it exactly, and Dependabot's bump to 6.1.1 made the test install fail on `main`.

### Fixed

- A dashboard card whose entity lookup failed stayed on the error until the entity registry changed. It now retries after 30 seconds or at once when the registry changes, never on every state update, and a card removed while waiting to retry loads again when it's shown. [#107](https://github.com/tinkerologie/ha-vault/issues/107)
- Dashboard cards no longer report good news when something is wrong: one tested status model drives every card, failed jobs show as failed, and unavailable data shows as unknown instead of healthy, covered or running. The made-up 0-100 health score is replaced by a plain status with its reasons. [#94](https://github.com/tinkerologie/ha-vault/issues/94)
- Protected and 3-2-1 no longer overstate coverage: Protected counts items in restore points out of every item Vault can see, and 3-2-1 checks the destinations jobs actually back up to, shows unmet rules as not met, says "Likely met" rather than "Met", and says what it can't verify. A job whose status is unavailable also keeps the server from reading healthy. [#95](https://github.com/tinkerologie/ha-vault/issues/95)
- Next Run shows the scheduled time instead of the first job found, job counts agree across cards, jobs show whether they're enabled, Recent Activity is newest first with each run's real outcome, counts are pluralized, and Storage only shows the selected server's destinations. [#96](https://github.com/tinkerologie/ha-vault/issues/96)
- Cards no longer clip in sections views: lists size automatically, summary cards default to half a section, the summary card spans the full width, layouts use container queries, and `getCardSize()` matches the real height. [#97](https://github.com/tinkerologie/ha-vault/issues/97)
- Restores are no longer reported as backups. A job's backup sensors (status, last run, size, duration, items, last run successful) describe its latest backup, the status reads `restoring` while a restore runs, and the cards say "Restore in progress" and "Restoring". Restore runs fire `vault_restore_started`, `vault_restore_completed` and `vault_restore_failed` instead of the `vault_backup_*` events, and the job's event entity gets `restore_*` event types, so backup automations no longer trigger on restores.
- The job progress sensor follows Vault's per-item progress events, which often carry no job ID, so it advances during a backup or restore instead of staying at 0%. Late events after a run finishes are ignored, and progress never goes backwards within a run.
- Container, VM and folder discovery reads Vault's `{"items": [...]}` responses, which were previously read as empty.

## [2026.10.1] - 2026-10-07

### Fixed

- **Storage Destinations Capacity & Display**: Resolved issue where Storage card and unified dashboard card showed no destinations when storage entities were reported in units such as TB or when total space sensors were not registered. Storage sensors now also expose raw byte capacities (`free_bytes`, `used_bytes`, `total_bytes`) as attributes for instant fallback, and `storage-card` gracefully discovers all storage targets.
- **Protected Items Coverage**: Fixed Protected card and unified dashboard card displaying `0 / 0` when `jobs_total` / `jobs_enabled` entities were not enabled in Home Assistant's entity registry. The card now calculates protected items from `items_backed_up` and dynamically discovers configured jobs from active status entities.
- **Data Size & Duration Formatting**: Added unit-aware parsing for TB/GB/MB/KB states in `dashboard-cards-base`, prevented 40 TB from formatting as 41 B, supported string duration representations (e.g. `1m 37s`), and added fallback to event entity attributes (`size_bytes`).
- **Next Run & Activity Feeds**: Enabled automatic job status fallback when job count sensors are disabled, and humanized future run hours and minutes cleanly.

## [2026.10.0] - 2026-10-07

### Added

- **Modular Lovelace Dashboard Cards** ([#63](https://github.com/tinkerologie/ha-vault/pull/63)): Complete set of 11 customizable Lit 3 custom elements for Home Assistant dashboards matching the native Vault plugin UI:
  - `custom:vault-health-card`: Radial health score ring with gradient meter and status badges.
  - `custom:vault-protected-card`: Protected Docker containers / VMs count with coverage progress bar.
  - `custom:vault-next-run-card`: Scheduled backup countdown and previous run summary.
  - `custom:vault-last-backup-card`: Last backup status badge, byte size, duration, and humanized timestamp.
  - `custom:vault-progress-card`: Active runner job tracking with percent bar, step indicator, and idle state.
  - `custom:vault-rules-card`: Interactive 3-2-1 backup rule compliance checklist (3 copies, 2 media, 1 offsite).
  - `custom:vault-jobs-card`: Backup job cards with one-click "Run Now" service triggers and direct "Restore" deep links to Unraid.
  - `custom:vault-activity-card`: Recent backup activity feed with item check chips, durations, and sizes.
  - `custom:vault-storage-card`: Storage destination cards with capacity progress bars and health badges.
  - `custom:vault-anomalies-card`: Anomaly detection alert box with severity icons and resolution badges.
  - `custom:vault-dashboard-card`: Master unified card combining all tiles into a responsive layout matching the Vault plugin UI.
- **Dynamic Frontend Card Resource Serving** ([#63](https://github.com/tinkerologie/ha-vault/pull/63)): Added `frontend.py` serving the card bundle via Home Assistant's static HTTP path config, automatically registering module resources in Lovelace storage collections with cache-busting SHA-256 digests.
- **Playwright Browser Regression Suite** ([#63](https://github.com/tinkerologie/ha-vault/pull/63)): Added 12 end-to-end browser tests verifying element registration, template rendering, and button service triggers.
- **CI Test Workflow** ([#63](https://github.com/tinkerologie/ha-vault/pull/63)): Added `.github/workflows/test.yml` covering backend validation, unit tests, Playwright browser tests, artifact trace uploads, and frontend bundle synchronization checks.

### Changed

- **Modernized to Home Assistant 2026+ and Gold Quality Scale** ([#63](https://github.com/tinkerologie/ha-vault/pull/63)): Manifest keys sorted alphabetically, quality scale set to `gold`, and `after_dependencies` declared for frontend and Lovelace integration lifecycle.
- **Updated Device Registry Lookups** ([#63](https://github.com/tinkerologie/ha-vault/pull/63)): Migrated deprecated `device_registry.async_get_device` references in test fixtures to `device_registry.async_get_device_by_identifier`.
- **Refined Repairs Flow Typing** ([#63](https://github.com/tinkerologie/ha-vault/pull/63)): Updated `RepairsFlowResult` return types in `repairs.py` for modern Home Assistant typing conventions.

## [2026.06.06] - 2026-06-20

### Added

- **UI-based removal of orphaned devices** ([#34](https://github.com/tinkerologie/ha-vault/issues/34)): Implemented `async_remove_config_entry_device` so Home Assistant's device UI can remove orphaned backup-job or storage-target devices without a full integration reload. The main Vault device is protected from accidental deletion; any other device may be removed manually via the UI.

## [2026.06.05] - 2026-06-14

### Fixed

- **Zeroconf discovery no longer crashes with AttributeError** ([#30](https://github.com/tinkerologie/ha-vault/issues/30)): The config flow was attempting to use dictionary `.get()` method on a `ZeroconfServiceInfo` dataclass object passed by Home Assistant during device discovery. Now correctly uses attribute access (`.host`, `.port`, `.properties`) instead of dictionary access, and properly handles `None` values for port with fallback to `DEFAULT_PORT`.

## [2026.06.04] - 2026-06-14

### Added

- **Auto-discovery of Vault daemons via zeroconf/mDNS** ([#28](https://github.com/tinkerologie/ha-vault/issues/28)): Home Assistant can now automatically discover Vault instances on the local network using the `_vault._tcp.local.` service type. When a Vault daemon is running and bound to a non-loopback address, it appears in Settings → Devices & Services with automatic host/port detection and TLS configuration from mDNS advertisements. Users can confirm discovery with optional API key authentication if required.

## [2026.06.03] - 2026-06-13

### Added

- **Anomaly alerts now flow into Home Assistant** ([#27](https://github.com/tinkerologie/ha-vault/issues/27)): the coordinator polls Vault's open anomalies (failure streaks, size drift, etc. — the same alerts Vault sends to Unraid notifications)
  - New **"Open anomalies" sensor** with per-anomaly details (detector, severity, summary, affected job) as attributes
  - New per-job **"Problem" binary sensor** that turns on while the job has an open anomaly
  - `anomaly.raised` / `anomaly.updated` / `anomaly.resolved` / `anomaly.acknowledged` and `baseline.updated` WebSocket events are now forwarded to the Home Assistant event bus (`vault_anomaly_*`, `vault_baseline_updated`)
- **New `vault_backup_failed` bus event**: a `job_run_completed` WebSocket message with a `failed`/`partial` status now fires `vault_backup_failed` instead of `vault_backup_completed`, so automations can no longer mistake a failed backup for a successful one ([#27](https://github.com/tinkerologie/ha-vault/issues/27))
- **New `missing_items_detected` event type** on the per-job event entities, fired when Vault skips items that no longer exist on the server (with the item list as attributes) — previously these runs looked like clean completions
- **Instant entity sync after state changes**: job start/completion, verify completion, storage health/capacity changes, anomaly updates, stale-item detections, config changes, and imports now trigger an immediate (debounced) coordinator refresh, so sensors update within ~1 second instead of waiting up to 60 seconds for the next poll

### Fixed

- **Integration no longer locks up during backup runs** ([#27](https://github.com/tinkerologie/ha-vault/issues/27)): Vault reports `null` for fields like `duration_seconds` while a run is in progress, which crashed every coordinator poll for the duration of the run and made all entities unavailable (the "lockup" seen when stress-testing the backup buttons). API models now treat explicit nulls as missing values, and unexpected payload shapes mark the update as failed instead of raising an unhandled error
- **Failed backups no longer show as completed** ([#27](https://github.com/tinkerologie/ha-vault/issues/27)): the combination of the lockup fix (status sensors froze mid-run) and the corrected completion event mapping means job status, "Last run successful", and event entities now reflect failures in real time
- **WebSocket event payloads are no longer dropped**: `stale_items_detected` (count + items), `activity` (log entry), and anomaly events (full anomaly data) previously arrived on the Home Assistant bus with only their type — the payload fields were missing from the event model
- `async_get_anomalies` API client method now unwraps the `{"anomalies": [...]}` response envelope (it previously always returned an empty list)

## [2026.06.02] - 2026-06-13

- Branding updates

## [2026.06.01] - 2026-06-13

### Added

- **Event platform**: New per-job event entities (`event.<job>_last_event`) exposing the backup lifecycle (`backup_started`, `backup_completed`, `backup_failed`) driven by WebSocket push events
- **Storage health and capacity sensors**: Per-destination health status, free/used/total space sensors (used/total disabled by default), populated from data already polled by the coordinator
- **Repair issues**: A repair issue is raised when a storage destination reports an unhealthy health check or an open circuit breaker, and cleared automatically when it recovers
- **Stale entity cleanup**: Entities belonging to jobs or storage destinations that are deleted or renamed (while running or while Home Assistant was offline) are now removed from the entity registry automatically
- **Live progress updates**: Per-job progress sensors now update instantly from WebSocket progress events instead of waiting for the next poll
- WebSocket events fired on the Home Assistant bus now include the `entry_id`, so automations can distinguish multiple Vault instances

### Fixed

- **API client timeout now covers response body reads** — a stalled response could previously hang the coordinator indefinitely
- **Authentication failures during per-job data fetches now trigger the reauth flow** instead of being silently logged as warnings
- **Backup progress tracking moved from `hass.data` to config entry runtime data**, fixing job-ID collisions when multiple Vault instances are configured (Quality Scale `runtime-data` rule)
- **WebSocket listener is now registered before connecting**, so events arriving immediately after connect are no longer dropped
- **Service calls now validate that the target config entry is loaded** and raise translated `ServiceValidationError`s instead of failing with an internal error
- **Reconfigure flow updates the config entry unique ID** when host/port changes and aborts on collision with another entry
- **Device "Visit" link now opens the Unraid web UI** (`http://<host>`) instead of the non-browsable Vault API port
- **Diagnostics now redact the full payload** including settings keys that may contain secrets (webhook URLs, passphrases, tokens)
- Jobs/storage list API responses with unexpected shapes now raise an error instead of being treated as empty (protects entity cleanup from wiping entities on malformed payloads)
- Added `CONFIG_SCHEMA = config_entry_only_config_schema` for hassfest compliance

### Changed

- **Human-friendly entity values across the board:**
  - Job durations show as adaptive text (`51s`, `3m 29s`, `1h 12m`) instead of raw seconds; the raw value remains available in the `duration_seconds` attribute
  - Data sizes auto-scale their display unit (MB/GB/TB) to the value instead of always showing bytes or GB
  - "Runner current job ID" became "Runner active job" and shows the running job's name (or `idle`) instead of a numeric ID
  - Progress sensors report `0 %` when no backup is running instead of `unknown`
  - "Last failure reason" reports `No failures` after a successful run instead of `unknown`
  - Capacity sensors report `unknown` (instead of a misleading `0 GB`) for remote destinations that don't support capacity probing (S3, WebDAV)
- **BREAKING: Entity unique IDs are now derived from immutable job/storage IDs** (`job_<id>_<key>`, `storage_<id>_<key>`) instead of name slugs. Jobs with names that slugify identically no longer collide, and renaming a job no longer orphans its entities — entity names now follow renames automatically. Entities registered by previous versions are removed and re-created on first start (friendly entity IDs are unchanged since they derive from names)
- Sensor, binary sensor, and event platforms set `PARALLEL_UPDATES = 0` (recommended for read-only coordinator platforms); progress sensors use the shared `PERCENTAGE` constant

## [2026.06.00] - Initial release

### Added

- **Core Integration**: Full Vault backup plugin integration for Home Assistant with secure API client
- **Configuration Flow**: Setup wizard with connection validation and multiple config entry support
- **Coordinator Pattern**: DataUpdateCoordinator for efficient data fetching with configurable intervals
- **WebSocket Real-time Events**: Direct event streaming from Vault with 20+ event types mapped to Home Assistant event bus
- **Entities**:
  - Sensors: Current job status, queue length, storage metrics, runner status
  - Binary Sensors: Connection status, runner active status
  - Buttons: Quick-trigger backup jobs
- **Service Actions**:
  - `vault.run_backup` - Trigger immediate backup of any Vault job
  - `vault.restore` - Restore items from backup restore points
  - `vault.test_storage` - Test connectivity to storage destinations
- **Diagnostics**: Sensitive data redaction for troubleshooting
- **Repairs**: Issue detection and guided repair flows
- **Automation Support**: Comprehensive automation examples for:
  - Backup before Home Assistant updates
  - Daily automatic backups
  - Critical addon backup triggers
  - Storage maintenance workflows
- **Documentation**:
  - Getting Started guide
  - Configuration reference
  - Automation ideas and examples with best practices

### Fixed

- Runner status null safety in sensor queries
- DevContainer configuration JSON structure

### Dependencies

- aiohttp for async HTTP client
- Pydantic v2 for data validation
- Home Assistant 2025.7.0+
