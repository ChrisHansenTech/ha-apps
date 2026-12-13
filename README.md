# ChrisHansenTech Home Assistant Apps

Official Home Assistant App repository for projects maintained by [ChrisHansenTech](https://github.com/ChrisHansenTech).

[![Open your Home Assistant instance and show the add add-on repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FChrisHansenTech%2Fha-apps)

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

## Repository Architecture

This repository distributes **Home Assistant App metadata only** (`repository.yaml`, `config.yaml`, translations, documentation, changelogs, and icons). Application source code, tests, runtime wrappers, and container builds remain in each project's authoritative source repository. Prebuilt multi-architecture container images are published to GitHub Container Registry (`ghcr.io`) using immutable semantic version tags.

## Release Management & Automation

When a new release is tagged in a source repository (such as `ChrisHansenTech/doorbell-mqtt-unifi`):

1. The source repository builds, tests, and publishes the versioned multi-architecture container image to GHCR.
2. After verifying both `linux/amd64` and `linux/arm64` manifests exist on GHCR, the source workflow sends a `repository_dispatch` event to this repository.
3. [`.github/workflows/sync-release.yml`](.github/workflows/sync-release.yml) verifies the published GHCR manifest, updates the App's `config.yaml` version and `CHANGELOG.md`, validates all manifests via [`scripts/validate_apps.py`](scripts/validate_apps.py), and opens a pull request against `main`.

## Release Candidate Testing (`#testing` Branch)

This repository preserves a dedicated **`testing`** branch so release candidates can be installed and upgraded in a Home Assistant lab environment without affecting users subscribed to the stable `main` branch:

1. **Publish a multi-arch RC image** in the source repository (for example, `Actions → Home Assistant App Image → Run workflow` with `app_version=0.3.1`, `ha_version=0.3.2-rc.1`, `sync_ha_apps=false`).
2. **Update the `testing` branch** in this repository (`doorbell-mqtt-unifi/config.yaml` `version` and `CHANGELOG.md`), validate with `python3 scripts/validate_apps.py`, and push to `origin testing` — leaving `main` completely untouched.
3. **Install or update in a lab Home Assistant instance** using `https://github.com/ChrisHansenTech/ha-apps#testing`. Subsequent RC bumps pushed to `testing` appear through Home Assistant's normal App Store update flow (**Settings → Apps → App Store → ⋮ → Check for updates**).
4. Once validated, publish the official release tag in the source repository and merge the synchronized release PR into `main`.

## License

MIT License — see [LICENSE](LICENSE).
