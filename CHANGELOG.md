# Changelog

## Unreleased

- Add MindReset Read Pico (`read_pico`) with a 16-bit parallel EPD, 1-bit SDMMC and passive I²C device descriptions. Applications handle the PMU handshake and panel power.
- Build and test all profiles and standalone consumers with ESP-IDF 6.1.1. Keep ESP Board Manager 0.7.6 and `esp-bmgr-assist==0.8.4`.
- Exclude Git worktree metadata from component archives, list the LilyGo T5S3 display PMIC and check the shared SD power policy.

## 0.1.0 — Initial release

- 19 selectable e-paper profiles covering ESP32, ESP32-C3, ESP32-C61 and ESP32-S3. The X3 profile lists both UC8253 and UC8279D as controller candidates.
- SPI and 8-bit parallel panel descriptions, shared and dedicated SDSPI, 1-bit and 4-bit SDMMC, optional GT911 touch and board-specific rail control.
- A standalone [board inspection example](examples/board_info/) and [configuration reference](API.md) for ESP Board Manager 0.7.6 with ESP-IDF 5.5.4.
- Automated wiring checks, generated configuration verification, per-profile builds and package tests. Physical hardware validation remains pending. See [known limits](docs/READERS.md).
