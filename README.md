# Ink Boards

[简体中文](README_ZH.md) · [Hardware notes](docs/hardware.md) · [Board layout](docs/BOARDS.md) · [Test app](ci/test_app)

A standalone collection of e-paper reader board definitions for [ESP Board Manager](https://github.com/espressif/esp-board-manager). This repository is an **ESP-IDF component at its root**. Each reader lives in `boards/<board_id>/` following the [Waveshare board pack](https://github.com/waveshareteam/waveshare_boards) layout. The application chooses the panel driver, graphics stack and firmware.

## Board catalog

<!-- BEGIN SUPPORTED BOARDS -->

| Board ID | Target | Native pixels | Card bus | Input | Other hardware |
| --- | --- | --- | --- | --- | --- |
| [xteink_x3](boards/xteink_x3/) | ESP32-C3 | 792 × 528 | Shared SPI | ADC keys + 1 GPIO | BQ27220, DS3231, QMI8658 |
| [xteink_x4](boards/xteink_x4/) | ESP32-C3 | 800 × 480 | Shared SPI | ADC keys + 1 GPIO | Battery ADC, USB detect |
| [xteink_x4_classic](boards/xteink_x4_classic/) | ESP32-S3 | 800 × 480 | 1-bit SDMMC | 7 GPIO | CW2017, BM8563, QMI8658 |
| [xteink_x4_pro](boards/xteink_x4_pro/) | ESP32-S3 | 800 × 480 | 1-bit SDMMC | 3 GPIO + GT911 | CW2017, BM8563, Dual frontlight |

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
- Read the panel wiring from `esp_board_manager_get_device_config("epd", &raw)` as `const dev_custom_epd_config_t *` from `gen_board_device_custom.h`. Its `peripheral_name` selects an existing `periph_spi_handle_t`. Attach your panel to its `spi_port` without initializing or freeing the bus again.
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
