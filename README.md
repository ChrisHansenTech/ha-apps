# ChrisHansenTech Home Assistant Apps

Official Home Assistant App repository for projects maintained by [ChrisHansenTech](https://github.com/ChrisHansenTech).

[![Open your Home Assistant instance and show the add add-on repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FChrisHansenTech%2Fha-apps)

![UniFi Protect G4 Doorbell Pro displaying a custom welcome animation alongside Home Assistant MQTT device controls and profile validation status](https://raw.githubusercontent.com/ChrisHansenTech/doorbell-mqtt-unifi/main/docs/images/doorbell-ha-demo.webp)

*Doorbell MQTT UniFi: physical UniFi Protect G4 Doorbell Pro displaying a custom animation alongside its discovered Home Assistant MQTT device and profile controls.*

## Available Apps

| App | Description | Supported Architectures | Source Repository |
| --- | --- | --- | --- |
| [Doorbell MQTT UniFi](doorbell-mqtt-unifi/README.md) | Local-only MQTT bridge for UniFi Protect G4 Doorbell Pro animations, ring sounds, and ad-hoc SFX | `amd64`, `aarch64` | [ChrisHansenTech/doorbell-mqtt-unifi](https://github.com/ChrisHansenTech/doorbell-mqtt-unifi) |

## Installation

> **Requirements:** Home Assistant Apps require **Home Assistant OS** or **Home Assistant Supervised**. Home Assistant Core and Home Assistant Container installations do not include the Supervisor App Store (use the standalone Docker image from the application's source repository instead).

### One-Click Setup

1. Click the **Add Repository to Home Assistant** badge above.
2. Confirm adding `https://github.com/ChrisHansenTech/ha-apps` in your Home Assistant instance.
3. Open **Settings → Apps → App Store**, locate **ChrisHansenTech Home Assistant Apps**, select an App, and click **Install**.

### Manual Setup

1. In Home Assistant, navigate to **Settings → Apps → App Store**.
2. Click the three-dots menu (`⋮`) in the top-right corner and select **Repositories**.
3. Paste `https://github.com/ChrisHansenTech/ha-apps` and click **Add**.
4. Close the dialog, refresh the App Store, and install the desired App.

For a complete step-by-step walkthrough for **Doorbell MQTT UniFi**, see the [Home Assistant App Setup Guide](https://chrishansen.tech/posts/doorbell-mqtt-unifi-home-assistant-app-setup/).

## Repository Architecture

This repository distributes **Home Assistant App metadata only** (`repository.yaml`, `config.yaml`, translations, documentation, changelogs, and icons). Application source code, tests, runtime wrappers, and container builds remain in each project's authoritative source repository. Prebuilt multi-architecture container images are published to GitHub Container Registry (`ghcr.io`) using immutable semantic version tags.

## Release Management & Automation

When a new release is tagged in a source repository (such as `ChrisHansenTech/doorbell-mqtt-unifi`):

1. The source repository builds, tests, and publishes the versioned multi-architecture container image to GHCR.
2. After verifying both `linux/amd64` and `linux/arm64` manifests exist on GHCR, the source workflow sends a `repository_dispatch` event to this repository.
3. [`.github/workflows/sync-release.yml`](.github/workflows/sync-release.yml) verifies the published GHCR manifest, updates the App's `config.yaml` version and `CHANGELOG.md`, validates all manifests via [`scripts/validate_apps.py`](scripts/validate_apps.py), and opens a pull request against `main`.
4. After the release PR is merged into `main`, [`.github/workflows/sync-testing.yml`](.github/workflows/sync-testing.yml) compares App versions between `main` and `testing` via [`scripts/check_testing_sync.py`](scripts/check_testing_sync.py):
   - If `main` has a newer release than `testing` (for example, `0.3.2` over `0.3.2-rc.1` or `0.3.1`), it opens a non-destructive merge pull request targeting `testing`.
   - If `testing` is already ahead on a newer release candidate (for example, `0.4.0-rc.1` while `0.3.2` lands on `main`), it skips automatically to preserve unreleased work and avoid downgrading `#testing` users.

## Release Candidate Testing (`#testing` Branch)

This repository preserves a dedicated **`testing`** branch so release candidates can be installed and upgraded in a Home Assistant lab environment without affecting users subscribed to the stable `main` branch.

### How `#testing` Updates Work

- **Pre-release testing:** Add `https://github.com/ChrisHansenTech/ha-apps#testing` in Home Assistant (**Settings → Apps → App Store → ⋮ → Repositories**) to install release candidates (e.g., `0.3.2-rc.1`).
- **Receiving stable releases:** When the corresponding stable release is merged to `main` and synced to `testing` (via a regular merge commit PR), Home Assistant recognizes the stable version as newer than the release candidate (for example, `0.3.2 > 0.3.2-rc.1`) and offers an in-place update through **Settings → Apps → App Store → ⋮ → Check for updates**.
- **When `testing` is ahead:** If `testing` is already hosting a newer release candidate (for example, `0.4.0-rc.1`), stable patch releases on `main` (such as `0.3.2`) will **not** overwrite or downgrade `testing`.

### Coexistence with the Stable Repository (`main`)

Home Assistant Supervisor generates each repository's slug prefix from the full repository URL, **including** `#testing`. As a result, `https://github.com/ChrisHansenTech/ha-apps` and `https://github.com/ChrisHansenTech/ha-apps#testing` are treated as two distinct repositories with separate `/addon_configs/<slug>` and `/data` storage.

- Both repositories can be added side by side without overwriting each other's files.
- **Do not run both App instances simultaneously against the same doorbell and MQTT broker using the same `device_instance`**, as they will contend for the same MQTT client ID and availability topic. Stop one instance first, or configure a separate `device_instance` (for example, `ha_test`) on the testing instance.

### Switching from `#testing` to Stable (`main`)

Because `#testing` and `main` have different Supervisor repository slugs, switching channels is a manual migration rather than an in-place repository swap:

1. Note your current App configuration options (especially `device_instance`, `mqtt_prefix`, `presets`, `sfx_presets`, and `default_assets`) and locate your testing files under `/addon_configs/<testing_slug>/`.
2. **Stop** the `#testing` App so it disconnects cleanly from MQTT.
3. Add the stable repository (`https://github.com/ChrisHansenTech/ha-apps`) if not already added, install **Doorbell MQTT UniFi** from it, and start it once (or create the directory) so `/addon_configs/<stable_slug>/` exists.
4. Copy your persistent files from `/addon_configs/<testing_slug>/` to `/addon_configs/<stable_slug>/` (`profiles/`, `sounds/`, `state/last_applied.json`, and optional `certs/`).
5. Enter the exact same `device_instance` and `mqtt_prefix` in the stable App's **Configuration** tab, save, and start the stable App.
6. Verify your existing Home Assistant MQTT device and entities reconnect cleanly, then uninstall the `#testing` App and remove `https://github.com/ChrisHansenTech/ha-apps#testing` from Repositories.

### Maintainer Release Candidate Procedure

1. **Publish a multi-arch RC image** in the source repository (for example, `Actions → Home Assistant App Image → Run workflow` with `app_version=0.3.2`, `ha_version=0.3.2-rc.1`, `sync_ha_apps=false`).
2. **Update the `testing` branch** in this repository (`doorbell-mqtt-unifi/config.yaml` `version` and `CHANGELOG.md`), validate with `python3 scripts/validate_apps.py`, and push to `origin testing` — leaving `main` untouched.
3. **Validate in a lab Home Assistant instance** subscribed to `https://github.com/ChrisHansenTech/ha-apps#testing`.
4. Once validated, publish the official release tag in the source repository, merge the synchronized release PR into `main`, and merge the automated `main` → `testing` sync PR (using a regular merge commit, never force-pushing `testing`).

## License

MIT License — see [LICENSE](LICENSE).
