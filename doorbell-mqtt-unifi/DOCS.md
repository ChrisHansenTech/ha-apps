# Doorbell MQTT UniFi — Home Assistant App Documentation

**Doorbell MQTT UniFi** bridges a **UniFi Protect G4 Doorbell Pro** with Home Assistant via MQTT, letting you switch welcome animations, ring sounds, and ad-hoc sound effects completely locally.

---

## Supported Environments & Hardware

### Home Assistant Installation Types

Home Assistant Apps require the Supervisor:

| Installation Type | Supported? | Notes |
| --- | --- | --- |
| Home Assistant OS (HAOS) | Yes | Recommended |
| Home Assistant Supervised | Yes | Supported |
| Home Assistant Container / Core | No (use standalone Docker) | See [standalone Docker instructions](https://github.com/ChrisHansenTech/doorbell-mqtt-unifi#option-2-standalone-docker) or the [Full Standalone Docker Setup Guide](https://chrishansen.tech/posts/doorbell-mqtt-unifi-full-setup/) |

### Supported Doorbell Hardware

- **Supported:** UniFi Protect G4 Doorbell Pro (`amd64` and `aarch64` Home Assistant hosts)
- **Not supported:** UniFi G4 Doorbell Lite, UniFi G6 Entry, UniFi G6 Entry Pro

---

## Prerequisites

1. **MQTT Broker & Integration**:
   - **Recommended:** Install and start the official **Mosquitto broker** App and enable the Home Assistant **MQTT** integration. This App will automatically discover the broker through the Supervisor.
   - **Alternative:** Any reachable external MQTT broker (disable **Automatic MQTT Broker Discovery** and enter your broker details).
2. **Doorbell SSH Enabled & UniFi Protect Recovery Code**:
   - The App connects locally to your G4 Doorbell Pro over **SSH/SCP** (TCP port `22`, default user `ubnt`) to upload animations and sounds, apply IPC/legacy updates, download active assets, validate profiles, and play ad-hoc SFX. UniFi Protect uses your **Recovery Code** as the SSH password for the doorbell's `ubnt` account.
   - In UniFi Protect, enable SSH for the doorbell and copy your **Recovery Code** from **UniFi Protect → Settings → System → Advanced → Recovery Code**.
   - Ensure your Home Assistant host can reach the doorbell on TCP port `22` (check firewall/VLAN rules if your cameras are on an isolated IoT VLAN).
   - **Security Warning:** Treat your Recovery Code as a sensitive password — it grants local SSH access to UniFi Protect devices. **Never** share it in screenshots, logs, GitHub issues, forum posts, or public configuration files.

---

## Initial Setup

*(For a full visual walkthrough, see the [Home Assistant App Setup Guide](https://chrishansen.tech/posts/doorbell-mqtt-unifi-home-assistant-app-setup/).)*

> **Warning — Do Not Run Alongside Standalone Docker for the Same Doorbell:** If you previously ran the standalone Docker container, **stop it before starting this App** (see [Migrating from Standalone Docker](#migrating-from-standalone-docker)). Running both simultaneously with the same `device_instance` / `mqtt_prefix` causes MQTT client ID and availability conflicts, and pointing two instances at the same physical doorbell overwrites active profiles and causes **Profile Validation** `mismatch` results.

1. Open the **Configuration** tab for **Doorbell MQTT UniFi**.
2. Set the required fields:
   - **Doorbell Host**: IP address or hostname of your UniFi G4 Doorbell Pro (e.g., `192.168.1.50`).
   - **UniFi Protect Recovery Code**: Paste your Protect Recovery Code (stored masked by Home Assistant and never written to plain-text config files or logs).
3. Verify **Automatic MQTT Broker Discovery** is enabled (default) if you use the Mosquitto broker App, or disable it and expand **Show unused optional configuration options** to enter manual MQTT settings.
4. Click **Save**, then switch to the **Info** tab and click **Start**.
5. Check the **Log** tab to verify:
   - MQTT broker connection succeeds.
   - Configuration loads without errors.
6. Navigate to **Settings → Devices & Services → MQTT** — the device **UniFi Doorbell MQTT Service** (or **UniFi Doorbell MQTT Service (\<Instance\>)**) will appear automatically.
7. Press the **Test Config** button entity in Home Assistant to verify SSH connectivity and asset upload to the doorbell.

<img src="https://raw.githubusercontent.com/ChrisHansenTech/doorbell-mqtt-unifi/main/docs/images/ha-mqtt-device.webp" alt="Home Assistant MQTT device page for UniFi Doorbell MQTT Service showing Asset download, SFX presets, Last applied profile, Custom directory, Presets, Reapply last profile, Test config, Validate profile, Last asset download, Last error, Profile validation, and Status entities" width="640" />

*Discovered Home Assistant MQTT device and entities after successful setup.*

---

## Configuration Reference

The Home Assistant **Configuration** tab is the **sole source of truth** for application settings. You do not need to edit any `config.json` file manually; the App generates its internal runtime configuration on startup and keeps secrets exclusively in process memory/environment variables.

<img src="https://raw.githubusercontent.com/ChrisHansenTech/doorbell-mqtt-unifi/main/docs/images/ha-app-config.webp" alt="Home Assistant App Configuration tab for Doorbell MQTT UniFi showing masked UniFi Protect Recovery Code, automatic MQTT broker discovery, IPC apply method, and Profile Presets" width="420" />

*Home Assistant App Configuration tab with masked credentials, automatic MQTT discovery, and profile preset management.*

### Core Options

| Option | Default | Description |
| --- | --- | --- |
| `doorbell_host` | `""` *(required)* | IP address or hostname of the G4 Doorbell Pro. |
| `unifi_recovery_code` | `""` *(required)* | UniFi Protect Recovery Code (masked password field). |
| `mqtt_auto_discover` | `true` | Discover MQTT broker credentials from Home Assistant Supervisor (`services: mqtt:want`). |
| `device_instance` | `"default"` | Logical instance identifier used for MQTT topics, client ID, device name, and unique IDs. Changing this later creates a new device in Home Assistant. |
| `apply_method` | `"ipc"` | `ipc` (<2s in-memory apply, supports profile validation) or `legacy` (~30s `.conf` patch + process restart). |
| `log_level` | `"info"` | `debug`, `info`, `warn`, or `error`. |
| `presets` | `[{ name: "Christmas", directory: "christmas" }]` | List of `{ name, directory }` mappings for profile presets. Fresh installs include the seeded `Christmas` example preset; upgrades preserve existing user presets (including an empty list). |
| `sfx_default_volume` | `100` | Global fallback volume (`0`–`100`) for ad-hoc SFX presets. |
| `sfx_presets` | `[]` | List of `{ name, file, volume? }` mappings for ad-hoc SFX files under `sounds/`. |
| `default_assets` | disabled | Optional fallback welcome animation and/or ring sound plus virtual `Default` preset. |

### Optional / Advanced Options

Toggle **Show unused optional configuration options** in the Configuration tab to adjust:

- **SSH overrides:** `doorbell_port` (default `22`), `doorbell_username` (default `ubnt`)
- **Manual MQTT broker:** `mqtt_host` (max 39 characters in `v0.3.x`), `mqtt_port` (default `1883`), `mqtt_username`, `mqtt_password`
- **MQTT namespacing & protocol:** `mqtt_prefix` (default `chrishansentech`), `mqtt_client_id`, `mqtt_qos` (`0`–`2`, default `1`), `mqtt_keepalive` (`5`–`3600`, default `30`), `mqtt_clean_session` (`true`), `mqtt_retained_online` (`true`)
- **MQTT TLS / mTLS:** `mqtt_tls_enabled`, `mqtt_cafile`, `mqtt_certfile`, `mqtt_keyfile`, `mqtt_keypass`

### Automatic vs. Manual MQTT Behavior

- **Automatic (`mqtt_auto_discover: true`, `mqtt_host` empty):** Queries the Supervisor MQTT service automatically. If Mosquitto advertises TLS (`ssl: true`) and you leave `mqtt_cafile` blank, the App defaults to the container's system CA bundle (`/etc/ssl/certs/ca-certificates.crt`). For self-signed or local CAs, place your CA file in Home Assistant's `/ssl/` directory or the App's `certs/` directory and set `mqtt_cafile` (e.g., `/ssl/ca.crt` or `/config/certs/ca.crt`).
- **Manual (`mqtt_auto_discover: false`):** Skips Supervisor discovery and connects directly to `mqtt_host` / `mqtt_port`.
- **Manual host override:** If `mqtt_host` is filled in while `mqtt_auto_discover` is still `true`, the App logs a warning and honors the explicit manual MQTT settings.

---

## Persistent Storage & File Locations

This App uses Home Assistant's dedicated App configuration storage (`app_config`), mounted inside the container at `/config` and exposed on the Home Assistant host at:

```text
/addon_configs/<repo_prefix>_doorbell_mqtt_unifi/
```

*(For example, `/addon_configs/abc12345_doorbell_mqtt_unifi/` — look for the folder ending in `_doorbell_mqtt_unifi` inside the `addon_configs` share.)*

### Directory Layout

```text
/addon_configs/<repo_prefix>_doorbell_mqtt_unifi/   (container: /config)
├── profiles/                  # Your profile folders (each with profile.json, .png, .ogg/.wav)
│   ├── default-assets/        # Optional shared fallback assets when default_assets is enabled
│   ├── downloads/             # Profiles captured using the "Asset Download" button
│   └── christmas/
│       ├── profile.json
│       ├── christmas.png
│       └── christmas.ogg
├── sounds/                    # Ad-hoc SFX files (.ogg or .wav)
├── state/                     # Persistent runtime state
│   └── last_applied.json
└── certs/                     # Optional: custom MQTT TLS CA or client certificates
```

Additional mounts managed by Supervisor:

- **`/data`** *(private, backed up automatically)*: Stores Home Assistant `options.json` and the generated runtime `config.json` (which never contains secrets).
- **`/media`** *(read-only)*: Mounted to provide the foundation for future dynamic audio / TTS features. Dynamic media playback is not implemented in this version.
- **`/ssl`** *(read-only)*: Allows referencing certificates stored in Home Assistant's `/ssl` folder for MQTT TLS.

### Accessing Files

You can manage files in `addon_configs/<slug>/profiles` and `addon_configs/<slug>/sounds` using any standard Home Assistant file access App:

- **Samba Share** (enable the `addon_configs` share in Samba configuration)
- **Studio Code Server** (browse `/addon_configs/<slug>`)
- **File Editor**
- **Advanced SSH & Web Terminal** (browse `/addon_configs/<slug>`)

Startup initialization creates missing `profiles/`, `sounds/`, and `state/` folders and **never overwrites** existing user files. On a fresh installation (when the App's internal runtime config does not yet exist), it also seeds the built-in `christmas` example profile into `profiles/christmas/` (unless `profiles/christmas/` already exists); restarts, upgrades, and backup restores never recreate deleted example profiles.

---

## Managing Profiles & Example Assets

> **Ready-to-Use Example Profile:** Fresh installations automatically seed the `christmas` example profile into `profiles/christmas/` and preconfigure a matching **Christmas** entry under **Profile Presets**, so you can try a custom animation and ring sound immediately from Home Assistant's **Presets** selector. If you later remove the preset or delete `profiles/christmas/`, it will not be recreated on restarts or upgrades.

### Recommended Profile Creation Workflow (No Manual JSON or Docker Commands)

The easiest way to create profiles does **not** require manually writing `profile.json`, converting animation/audio assets, or running Docker commands:

1. Configure your desired welcome animation and ring sound using the official **UniFi Protect** application.
2. Press the **Download Assets** entity on the Doorbell MQTT UniFi device in Home Assistant.
3. Access the downloaded profile under `/addon_configs/<slug>/profiles/downloads/<YYYYMMDD_HHMMSS>/` using **Samba Share**, **Studio Code Server**, or another compatible file management App.
4. Move and rename the downloaded profile directory into your desired location under `profiles/` (for example, `profiles/christmas`).
5. Open the Doorbell MQTT UniFi **Configuration** tab and add the profile's display name and directory name under **Profile Presets**.
6. Click **Save** and restart the App when prompted.
7. Select the profile using the discovered Home Assistant **Presets** MQTT entity.

### Option 2: Install Custom or Example Profiles Manually

1. Create a folder under `profiles/` (for example, `profiles/christmas/`).
2. Add a valid `profile.json` (`schemaVersion: 1`), a 240×240 sprite-sheet `.png`, and/or a `.ogg`/`.wav` ring sound (see the shared [Profiles Guide](https://github.com/ChrisHansenTech/doorbell-mqtt-unifi/blob/main/docs/profiles.md) for the `profile.json` schema, asset format requirements, and default-asset precedence rules).
3. Add the preset entry under **Profile Presets** in the Configuration tab, save, and restart the App.
4. You can also test any folder under `profiles/` without adding it to presets by entering its folder name in the **Custom Directory** text entity in Home Assistant.

> **Tip:** Press **Test Config** at any time to apply the built-in test profile (`test-profile`) bundled inside the App image to confirm SSH uploads and doorbell rendering work end to end.

---

## Managing Ad-Hoc Sound Effects (SFX)

1. Place `.ogg` or `.wav` files into `addon_configs/<slug>/sounds/`.
2. In the App Configuration tab, add entries under **Ad-Hoc SFX Presets**, for example:
   ```yaml
   - name: "Welcome Chime"
     file: "chime.ogg"
     volume: 85
   ```
3. Save and restart the App.
4. Select any preset from the **SFX Presets** entity in Home Assistant to play it immediately on the doorbell speaker without changing your active ring profile.

---

## Migrating from Standalone Docker

You can migrate from standalone Docker while keeping your existing Home Assistant entities, history, and automations intact:

1. **Note your existing identifiers** from your standalone Docker `config.json` / environment variables:
   - `MQTT_INSTANCE` (or `mqtt.instance`, default `default`)
   - `MQTT_PREFIX` (or `mqtt.prefix`, default `chrishansentech`)
   - `UNIFI_APPLY_METHOD` (default `ipc`)
   - `presets`, `sfx`, and `defaultAssets` settings
2. **Stop the standalone Docker container** so two instances do not connect with the same `client_id` or publish conflicting availability messages.
3. **Install the Home Assistant App** and start it once (or create the directories) so `/addon_configs/<slug>/` exists.
4. **Copy your persistent data** from the standalone Docker volumes into `/addon_configs/<slug>/`:
   - Standalone `/profiles/*` → `/addon_configs/<slug>/profiles/`
   - Standalone `/sounds/*` → `/addon_configs/<slug>/sounds/`
   - Standalone `/config/state/last_applied.json` → `/addon_configs/<slug>/state/last_applied.json`
   - *(Optional)* Standalone `/config/certs/*` → `/addon_configs/<slug>/certs/`
5. **Enter your settings** in the Home Assistant App **Configuration** tab — importantly using the **exact same `device_instance` and `mqtt_prefix`** (connected to the same MQTT broker) as your standalone container so Home Assistant automatically reuses your existing MQTT device, entities, history, dashboards, and automations without changes.
   - If you used `defaultAssets.directory: "/profiles/default-assets"` in standalone Docker, set `default_assets.directory` to `"default-assets"` (which resolves to `/config/profiles/default-assets`).
6. **Start the App** and verify in **Settings → Devices & Services → MQTT** that your existing device comes back online without creating duplicates.
7. Once verified, you can remove the old standalone Docker container.

> **Note:** Home Assistant Apps run one instance per installation. If you manage **multiple doorbells**, continue running standalone Docker containers (one container per doorbell with distinct `MQTT_INSTANCE` values).

---

## Updating, Backup, and Restore

### Updating

When a new version is released, Home Assistant displays an update notification in **Settings → Apps**. Click **Update** — Home Assistant pulls the new versioned image while preserving your Configuration options (`/data/options.json`), `profiles/`, `sounds/`, and `state/`.

### Backup and Restore

Both your App configuration (`/data`) and all files under `/addon_configs/<slug>` (`profiles/`, `sounds/`, `state/`, `certs/`) are automatically included in Home Assistant Full and Partial App backups (**Settings → System → Backups**).

Restoring a backup restores your configuration options, profiles, sound effects, and `last_applied.json` state automatically. *(The read-only `/media` folder is managed separately by Home Assistant's media backup option and is not duplicated inside this App's backup.)*

---

## Troubleshooting

### App fails to start with "Missing required setting 'doorbell_host'" or "'unifi_recovery_code'"
Open the **Configuration** tab, populate both **Doorbell Host** and **UniFi Protect Recovery Code**, click **Save**, and start the App again.

### "No MQTT broker service is registered with Home Assistant Supervisor (HTTP 404)"
The Mosquitto broker App is not installed or not running. Either install and start the official **Mosquitto broker** App, or disable **Automatic MQTT Broker Discovery** and enter your external broker's `mqtt_host`, `mqtt_port`, `mqtt_username`, and `mqtt_password`.

### "MQTT host ... exceeding the 39-character limit"
`doorbell-mqtt-unifi` `v0.3.x` limits `mqtt.host` to 39 characters. Use the broker's IP address or a shorter local hostname (for example `core-mosquitto` or `192.168.1.10`).

### MQTT TLS connection fails with certificate verification errors
When using a self-signed or private CA, copy the CA certificate to `/ssl/ca.crt` or `/addon_configs/<slug>/certs/ca.crt`, set `mqtt_cafile` to `/ssl/ca.crt` or `/config/certs/ca.crt`, save, and restart.

### SSH connection timeout or authentication failed (`ERROR_SSH_CONNECTION_FAILED` / `ERROR_SSH_CONNECTION_TIMEOUT`)
- **Authentication failed (`ERROR_SSH_CONNECTION_FAILED` `3001`: `SSH authentication failed` / log `Authentication failed for user 'ubnt'`):**
  - Re-copy your **Recovery Code** from **UniFi Protect → Settings → System → Advanced → Recovery Code** and verify there are no stray leading or trailing spaces (the App preserves password characters verbatim).
  - Confirm SSH is enabled on the doorbell and that `doorbell_username` is `ubnt` (unless intentionally customized).
  - Re-enter **UniFi Protect Recovery Code** in the **Configuration** tab, click **Save**, **Restart** the App, and press **Test Config** in Home Assistant.
- **Connection refused or timeout (`ERROR_SSH_CONNECTION_FAILED` `3001` / `ERROR_SSH_CONNECTION_TIMEOUT` `3003`):**
  - Confirm the doorbell IP address is reachable from the Home Assistant host on **TCP port 22**.
  - Check inter-VLAN firewall rules if Home Assistant and UniFi Protect cameras are on different VLANs — silently dropped TCP packets time out after **10 seconds** and report `ERROR_SSH_CONNECTION_TIMEOUT` (`3003`).

### Cannot see `/addon_configs/<slug>` over Samba
Open the **Samba Share** App configuration and confirm `addon_configs` is listed under `enabled_shares`, then restart Samba Share.

### Need More Help?
Set **Log Level** to `debug`, restart the App, reproduce the issue, and open a GitHub issue in [ChrisHansenTech/doorbell-mqtt-unifi](https://github.com/ChrisHansenTech/doorbell-mqtt-unifi/issues) with the sanitized logs (passwords and recovery codes are never printed to logs).
