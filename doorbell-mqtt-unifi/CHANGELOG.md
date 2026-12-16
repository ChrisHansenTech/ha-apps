# Changelog

## 0.3.2-rc.1

Release candidate built from `doorbell-mqtt-unifi` `dev` (`e3a06aa`) for live Home Assistant OS and physical G4 Doorbell Pro validation prior to `v0.3.2`.

- Published multi-architecture image `ghcr.io/chrishansentech/doorbell-mqtt-unifi-ha:0.3.2-rc.1` (`linux/amd64`, `linux/arm64`) wrapping `ghcr.io/chrishansentech/doorbell-mqtt-unifi:sha-e3a06aa`.
- Bundled `profiles/christmas/` into `/defaults/profiles/christmas/` and added atomic, crash-safe first-run seeding when `/data/config.json` does not yet exist (preserving existing user files, upgrades, and deletions).
- Updated default `options.presets` to include the `Christmas` example preset on fresh installations while preserving existing users' configured presets (including intentionally empty lists) on upgrade.
- Updated `DOCS.md` to document the seeded `Christmas` example profile, fixed the standalone Docker link anchor, and clarified the shared Profiles Guide link.

## 0.3.1

Initial official Home Assistant App release for `doorbell-mqtt-unifi` `v0.3.1`.

- Native Home Assistant App configuration UI with masked password fields (`unifi_recovery_code`, `mqtt_password`, `mqtt_keypass`) and English translations.
- Automatic MQTT broker discovery via Home Assistant Supervisor (`mqtt:want`) plus manual external MQTT broker and TLS/mTLS support.
- Persistent storage under `/addon_configs/<slug>` (`profiles/`, `sounds/`, `state/`) with full Home Assistant backup and restore integration.
- Read-only `/media` mount prepared as the foundation for future dynamic audio enhancements.
- Full feature parity with `doorbell-mqtt-unifi` `v0.3.1`: IPC and legacy apply modes, profile presets, custom directories, ad-hoc SFX presets, default/fallback assets (`Default` virtual preset), asset download, profile validation, reapply last profile, and Home Assistant MQTT discovery.
- Release notes: https://github.com/ChrisHansenTech/doorbell-mqtt-unifi/releases/tag/v0.3.1
