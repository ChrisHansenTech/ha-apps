# Changelog

## 0.3.1-rc.2

Release candidate built from the merged `dev` branch (`5fc03e5`, PR #76) via `.github/workflows/ha-image.yml` for validating Home Assistant's native App update mechanism (`0.3.1-rc.1` → `0.3.1-rc.2`).

- Published multi-architecture image `ghcr.io/chrishansentech/doorbell-mqtt-unifi-ha:0.3.1-rc.2` (`linux/amd64`, `linux/arm64`) wrapping the existing stable `doorbell-mqtt-unifi` `v0.3.0` binary.
- Validates the production `ha-image.yml` `workflow_dispatch` pipeline and native Home Assistant App upgrade preservation of options, profiles, sounds, and state.

## 0.3.1-rc.1

Release candidate for manual Home Assistant integration testing of [Issue #75](https://github.com/ChrisHansenTech/doorbell-mqtt-unifi/issues/75).

- Published multi-architecture Home Assistant App image `ghcr.io/chrishansentech/doorbell-mqtt-unifi-ha:0.3.1-rc.1` (`linux/amd64`, `linux/arm64`) wrapping the existing stable `doorbell-mqtt-unifi` `v0.3.0` application binary.
- Distributed via the `testing` branch (`https://github.com/ChrisHansenTech/ha-apps#testing`) for pre-merge validation in Home Assistant OS / Supervised.

## 0.3.0

Initial Home Assistant App release wrapping `doorbell-mqtt-unifi` `v0.3.0`.

- Native Home Assistant App configuration UI with masked password fields (`unifi_recovery_code`, `mqtt_password`, `mqtt_keypass`) and English translations.
- Automatic MQTT broker discovery via Home Assistant Supervisor (`mqtt:want`) plus manual external MQTT broker and TLS/mTLS support.
- Persistent storage under `/addon_configs/<slug>` (`profiles/`, `sounds/`, `state/`) with full Home Assistant backup and restore integration.
- Read-only `/media` mount prepared as the foundation for future dynamic audio enhancements.
- Full feature parity with `doorbell-mqtt-unifi` `v0.3.0`: IPC and legacy apply modes, profile presets, custom directories, ad-hoc SFX presets, default/fallback assets (`Default` virtual preset), asset download, profile validation, reapply last profile, and Home Assistant MQTT discovery.
- Release notes: https://github.com/ChrisHansenTech/doorbell-mqtt-unifi/releases/tag/v0.3.0
