# Ink Boards

[简体中文](README_ZH.md) · [Hardware notes](docs/hardware.md) · [Board layout](docs/BOARDS.md) · [Test app](ci/test_app)

A standalone collection of e-paper reader board definitions for [ESP Board Manager](https://github.com/espressif/esp-board-manager). This repository is an **ESP-IDF component at its root**. Each reader lives in `boards/<board_id>/` following the [Waveshare board pack](https://github.com/waveshareteam/waveshare_boards) layout. The application chooses the panel driver, graphics stack and firmware.

## Board catalog

See the [bring-up matrix](docs/READERS.md) for 20 selectable profiles including the UC8279d X3. Applications supply display waveforms, non-GT911 touch protocols, audio and sensor drivers. Conflicting M3 card and legacy Silkscreen light/battery lines are kept inactive.

<!-- BEGIN SUPPORTED BOARDS -->

| Board ID | Target | Frame | Panel interface and controller | Card bus | Input | Other hardware |
| --- | --- | --- | --- | --- | --- | --- |
| [m5paper_v11](boards/m5paper_v11/) | ESP32 | 960 × 540 | SPI / IT8951 | Shared SPI | 3 GPIO + GT911 | Battery ADC |
| [xteink_x3](boards/xteink_x3/) | ESP32-C3 | 792 × 528 | SPI / UC8253, UC8279D | Shared SPI | ADC keys + 1 GPIO | BQ27220, DS3231, QMI8658 |
| [xteink_x3_uc8279](boards/xteink_x3_uc8279/) | ESP32-C3 | 792 × 528 | SPI / UC8279D | Shared SPI | ADC keys + 1 GPIO | BQ27220, DS3231, QMI8658 |
| [xteink_x4](boards/xteink_x4/) | ESP32-C3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | Shared SPI | ADC keys + 1 GPIO | Battery ADC, USB detect |
| [onepage](boards/onepage/) | ESP32-C61 | 800 × 480 | SPI / SSD1677 | Shared SPI | ADC keys + 3 GPIO | Battery ADC, USB detect |
| [eego_a4](boards/eego_a4/) | ESP32-S3 | 768 × 552 | SPI / UC8279C | Dedicated SPI | 3 GPIO + GSLX680 | CW2015, PCF8563, LM3630A |
| [lilygo_t5s3](boards/lilygo_t5s3/) | ESP32-S3 | 960 × 540 | 8-bit / ED047TC1 | Dedicated SPI | 1 GPIO + GT911 | BQ27220, PCF8563, PWM frontlight |
| [m5paper_s3](boards/m5paper_s3/) | ESP32-S3 | 960 × 540 | 8-bit / ED047TC1 | Dedicated SPI | GT911 | PCF8563, Battery ADC, USB detect |
| [m5stack_paper_mono](boards/m5stack_paper_mono/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4-bit SDMMC | 2 GPIO + FT6336 | M5PM1, RX8130, BMI270, PMIC PWM |
| [m5stack_papercolor](boards/m5stack_papercolor/) | ESP32-S3 | 400 × 600 | SPI / ED2208 | Shared SPI | 3 GPIO | M5PM1, ES8311 |
| [metalio_eink4](boards/metalio_eink4/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 1-bit SDMMC | 2 GPIO + CST816S | BQ27220, PCF8563, SC7A20H, METALIO_MODULE |
| [murphy_m3](boards/murphy_m3/) | ESP32-S3 | 416 × 240 | SPI / UC8253 | Disabled (conflict) | 3 GPIO + CHSC6X | ES8388, Battery ADC, PWM frontlight |
| [murphy_m4](boards/murphy_m4/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4-bit SDMMC | 3 GPIO + FT6336U | Battery ADC, Dual frontlight |
| [picco](boards/picco/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, SSD2677 | 4-bit SDMMC | 4 GPIO + TMA525C | PCF8563, QMI8658, Battery ADC, PICCODUALLED |
| [seeed_e1001](boards/seeed_e1001/) | ESP32-S3 | 800 × 480 | SPI / UC8179 | Shared SPI | 3 GPIO | PCF8563, Battery ADC |
| [silkscreen](boards/silkscreen/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4-bit SDMMC | ADC keys + 1 GPIO | Light and battery pins unverified |
| [sticky](boards/sticky/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, SSD2677 | Shared SPI | 3 GPIO + GT911 | BQ27220, PCF8563, LSM6DS3 |
| [ws397](boards/ws397/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4-bit SDMMC | 4 GPIO | AXP2101, PCF85063, QMI8658 |
| [xteink_x4_classic](boards/xteink_x4_classic/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 1-bit SDMMC | 7 GPIO | CW2017, BM8563, QMI8658 |
| [xteink_x4_pro](boards/xteink_x4_pro/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 1-bit SDMMC | 3 GPIO + GT911 | CW2017, BM8563, Dual frontlight |

<!-- END SUPPORTED BOARDS -->

The [CI workflow](.github/workflows/ci.yml) builds the test app for each board with BMGR 0.7.6 and ESP-IDF 5.5.4. Hardware validation is pending. Select the exact model. Several power, display and key pins have different roles on adjacent models.

## Use in an ESP-IDF application

Start with ESP-IDF 5.5.4 in an activated shell. Add the two dependencies to the application's `main/idf_component.yml`.

```yaml
dependencies:
  espressif/esp_board_manager: "0.7.6"
  ink_boards:
    git: https://github.com/0x1abin/ink_boards.git
    version: main
```

Use a commit SHA in place of `main` for reproducible releases. For local development, replace the Git and version fields under `ink_boards` with `path: /path/to/ink_boards`. The directory name and dependency key help BMGR discover the board pack.

```sh
python -m pip install esp-bmgr-assist
idf.py bmgr -l
idf.py bmgr -b xteink_x4
idf.py build
```

The board selector generates the target, Kconfig defaults and C tables under the application's `components/gen_bmgr_codes/`. Rerun selection after editing YAML. Use a separate working directory for each parallel build. If needed, use `idf.py bmgr -b xteink_x4 -c /path/to/ink_boards/boards` to scan a local checkout explicitly.

## What the pack provides

- BMGR initializes the described buses, GPIOs and standard devices. Check the handles you need after initialization. SD and touch are opt-in.
- Read the panel wiring from `esp_board_manager_get_device_config("epd", &raw)` as `const dev_custom_epd_config_t *` from `gen_board_device_custom.h`. On SPI panels, `peripheral_name` selects an existing `periph_spi_handle_t`. Attach to its `spi_port` without reinitializing the bus. For LilyGo T5 S3 and PaperS3 read the parallel D0–D7 and control signals instead.
- `controller_candidates` is a list of possible panel variants. The application selects or detects the actual silicon and implements BUSY handling, waveforms and refresh. Battery, RTC, IMU and key-ladder records provide configuration only.
- Read the [startup and storage rules](docs/hardware.md) before driving a panel. The included [board_info example](ci/test_app/main/board_info.c) reports configuration without mounting media, probing the panel or sending refresh commands.

## Develop a board

Add `boards/<board_id>/` following the [board layout guide](docs/BOARDS.md). Run `python scripts/update_supported_boards_table.py` to update both indexes. CI discovers the board and its target from the YAML files.

```sh
python -m pip install PyYAML esp-bmgr-assist
python ci/scripts/board_pack.py
python scripts/update_supported_boards_table.py --check
cd ci/test_app
idf.py bmgr -b xteink_x4_pro
idf.py build
cd ../..
python ci/scripts/board_pack.py --generator ci/test_app/managed_components/espressif__esp_board_manager/gen_bmgr_config_codes.py
```

The optional generator check uses temporary application directories. Use a dedicated BMGR checkout for concurrent jobs because BMGR also regenerates its own Kconfig menu. Do not commit generated tables or a consumer's sdkconfig.
