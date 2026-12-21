# Doorbell MQTT UniFi

A lightweight, local-only Home Assistant App that bridges **UniFi Protect G4 Doorbell Pro** devices with **MQTT** and **Home Assistant**.

![UniFi Protect G4 Doorbell Pro displaying a custom welcome animation alongside Home Assistant MQTT device controls and profile validation status](https://raw.githubusercontent.com/ChrisHansenTech/doorbell-mqtt-unifi/main/docs/images/doorbell-ha-demo.webp)

*Physical UniFi Protect G4 Doorbell Pro displaying a custom animation alongside its Home Assistant MQTT controls.*

## Highlights

- **Fast local updates**: Apply custom welcome animations and ring sounds in under 2 seconds via IPC mode (or ~30 seconds in legacy mode).
- **Automatic MQTT discovery**: Automatically connects to the Home Assistant Mosquitto broker via Supervisor service discovery, or supports any external MQTT broker.
- **Native Home Assistant entities**: Automatically discovers Preset selector, Custom Directory input, Ad-Hoc SFX selector, Asset Download, Test Config, Profile Validation, Reapply Last Profile, and diagnostic status/error sensors.
- **Persistent storage & backups**: User profiles, sound effects, and application state persist across restarts, upgrades, and Home Assistant backups.
- **No cloud dependencies**: 100% local communication between Home Assistant, your MQTT broker, and your doorbell.

## Supported Hardware

- **Supported**: UniFi Protect G4 Doorbell Pro
- **Not supported**: UniFi G4 Doorbell Lite (no screen), UniFi G6 Entry (no screen), UniFi G6 Entry Pro (touchscreen)

See the **Documentation** tab (`DOCS.md`) for full installation, configuration, profile management, migration, and troubleshooting guides, or follow the step-by-step [Home Assistant App Setup Guide](https://chrishansen.tech/posts/doorbell-mqtt-unifi-home-assistant-app-setup/).
