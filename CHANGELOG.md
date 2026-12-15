# Changelog

## 0.1.0 — Initial release

- 20 selectable e-paper profiles covering ESP32, ESP32-C3, ESP32-C61 and ESP32-S3, including the dedicated X3 UC8279d variant.
- SPI and 8-bit parallel panel descriptions, shared and dedicated SDSPI, 1-bit and 4-bit SDMMC, optional GT911 touch and board-specific rail control.
- A standalone [board inspection example](examples/board_info/) and [configuration reference](API.md) for ESP Board Manager 0.7.6 with ESP-IDF 5.5.4.
- Automated wiring checks, generated configuration verification, per-profile builds and package tests. Physical hardware validation remains pending. See [known limits](docs/READERS.md).
