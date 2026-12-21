# Changelog

## 0.3.2

- Updated Doorbell MQTT UniFi Home Assistant App image to `0.3.2` (application `v0.3.2`).
- Upstream release notes: https://github.com/ChrisHansenTech/doorbell-mqtt-unifi/releases/tag/v0.3.2

## 0.3.1

Initial official Home Assistant App release for `doorbell-mqtt-unifi` `v0.3.1`.

- Native Home Assistant App configuration UI with masked password fields (`unifi_recovery_code`, `mqtt_password`, `mqtt_keypass`) and English translations.
- Automatic MQTT broker discovery via Home Assistant Supervisor (`mqtt:want`) plus manual external MQTT broker and TLS/mTLS support.
- Persistent storage under `/addon_configs/<slug>` (`profiles/`, `sounds/`, `state/`) with full Home Assistant backup and restore integration.
- Read-only `/media` mount prepared as the foundation for future dynamic audio enhancements.
- Full feature parity with `doorbell-mqtt-unifi` `v0.3.1`: IPC and legacy apply modes, profile presets, custom directories, ad-hoc SFX presets, default/fallback assets (`Default` virtual preset), asset download, profile validation, reapply last profile, and Home Assistant MQTT discovery.
- Release notes: https://github.com/ChrisHansenTech/doorbell-mqtt-unifi/releases/tag/v0.3.1
