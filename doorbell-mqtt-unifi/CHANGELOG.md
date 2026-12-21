# Changelog

## 0.3.2

Updated **Doorbell MQTT UniFi** Home Assistant App to `0.3.2` (application `v0.3.2`).

- **Default Christmas example profile & preset on fresh installs:** Bundled `profiles/christmas/` into `/defaults/profiles/christmas/` with crash-safe first-run seeding into `/addon_configs/<slug>/profiles/christmas/` and a preconfigured `Christmas` preset for fresh installations.
- **Upgrade & deletion preservation:** Existing installations preserve all configured options (including custom presets or an intentionally empty `presets: []` list), custom files, and deleted example profiles across restarts, upgrades, and Home Assistant backup restores.
- **Visual demonstrations & setup guides:** Embedded updated screenshots of the physical doorbell, discovered Home Assistant MQTT device/entities, and App Configuration UI, and linked the step-by-step Home Assistant App and Standalone Docker setup guides.
- **Security & operational clarity:** Expanded UniFi Protect Recovery Code security and `ERROR_SSH_CONNECTION_FAILED` (`3001`) troubleshooting guidance, added warnings against running Standalone Docker and the Home Assistant App simultaneously for the same doorbell, and fixed documentation links.
- Upstream release notes: https://github.com/ChrisHansenTech/doorbell-mqtt-unifi/releases/tag/v0.3.2

## 0.3.1

Initial official Home Assistant App release for `doorbell-mqtt-unifi` `v0.3.1`.

- Native Home Assistant App configuration UI with masked password fields (`unifi_recovery_code`, `mqtt_password`, `mqtt_keypass`) and English translations.
- Automatic MQTT broker discovery via Home Assistant Supervisor (`mqtt:want`) plus manual external MQTT broker and TLS/mTLS support.
- Persistent storage under `/addon_configs/<slug>` (`profiles/`, `sounds/`, `state/`) with full Home Assistant backup and restore integration.
- Read-only `/media` mount prepared as the foundation for future dynamic audio enhancements.
- Full feature parity with `doorbell-mqtt-unifi` `v0.3.1`: IPC and legacy apply modes, profile presets, custom directories, ad-hoc SFX presets, default/fallback assets (`Default` virtual preset), asset download, profile validation, reapply last profile, and Home Assistant MQTT discovery.
- Release notes: https://github.com/ChrisHansenTech/doorbell-mqtt-unifi/releases/tag/v0.3.1
