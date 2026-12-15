# Changelog

## Unreleased

- Added 16 reader profiles including a dedicated UC8279d X3, ESP32 and ESP32-C61 targets, parallel EPD data, dedicated SD SPI and 4-bit SDMMC.
- Added board-specific power handling, shared GT911 support and validation of the different bus layouts. See [bring-up limits](docs/READERS.md).

- Moved reader definitions to `boards/<board_id>/` and shared headers to `include/`. Reselect the same board to update generated paths.
- Moved the inspection app to `ci/test_app/`. The build matrix and both README catalogs now follow the board manifests.

## 0.1.0 — 2026-12-15

- Added Xteink X3, X4, X4 Pro and X4 Classic board descriptions for ESP Board Manager 0.7.6.
- Added per-board card wiring, optional SDMMC power sequencing, GT911 factory and dual-channel frontlight control on X4 Pro.
- Added a board inspection example and checks for pin collisions, unsafe card defaults, generated component metadata and board selection.
