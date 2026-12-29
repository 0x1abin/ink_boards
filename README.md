# Ink Boards

[简体中文](README_ZH.md) · [Configuration API](API.md) · [Hardware notes](docs/READERS.md) · [Changelog](CHANGELOG.md)

Ink Boards is an ESP-IDF component with 20 e-paper reader profiles for [ESP Board Manager](https://github.com/espressif/esp-board-manager) (BMGR). Select a board at build time to get its buses, pins, power sequences and device configuration. Your application supplies the display driver, waveforms, graphics and refresh policy.

**Hardware status** · Profiles are based on published references. CI checks configuration and compilation. Physical validation is pending. Check your exact board revision before flashing.

## Quick start

Use ESP-IDF 6.1.1 in an activated shell. In your application's `main/idf_component.yml`, declare both dependencies. For `read_pico`, use the local checkout below. This profile was added after v0.1.0.

```yaml
dependencies:
  espressif/esp_board_manager: "0.7.6"
  0x1abin/ink_boards: "0.1.0"
```

For Git, replace the Registry entry with the following dependency under `dependencies`.

```yaml
  ink_boards:
    git: https://github.com/0x1abin/ink_boards.git
    version: v0.1.0
```

For a local checkout, use the component root. Relative paths start at the manifest directory.

```yaml
  ink_boards:
    path: /path/to/ink_boards
```

Run from the application root. Replace both the chip and the board ID using the catalog below. For Git or Registry dependencies, resolve the pack before the first board scan. The separate bootstrap directory keeps the application’s first `sdkconfig` available for board defaults. Skip the `reconfigure` line for a local path.

```sh
python -m pip install esp-bmgr-assist==0.8.4
export IDF_TARGET=esp32c3
idf.py -B build-bootstrap -D SDKCONFIG=build-bootstrap/sdkconfig reconfigure
idf.py bmgr -l
idf.py bmgr -b xteink_x4
idf.py build
```

Reselect after editing YAML or updating the pack. BMGR writes the selection, Kconfig defaults and C tables to `components/gen_bmgr_codes/`. Use separate application directories for parallel builds.

## Board catalog

Use `xteink_x3` for both UC8253 and UC8279D panels. Your application must identify the controller. Frame dimensions can differ from physical panel orientation. See the [bring-up matrix](docs/READERS.md) for model-specific limits.

<!-- BEGIN SUPPORTED BOARDS -->

| Board ID | Target | Frame | Panel interface and controller | Card bus | Input | Other hardware |
| --- | --- | --- | --- | --- | --- | --- |
| [xteink_x3](boards/xteink_x3/) | ESP32-C3 | 792 × 528 | SPI / UC8253, UC8279D | Shared SPI | ADC keys + 1 GPIO | BQ27220, DS3231, QMI8658 |
| [xteink_x4](boards/xteink_x4/) | ESP32-C3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | Shared SPI | ADC keys + 1 GPIO | Battery ADC, USB detect |
| [xteink_x4_classic](boards/xteink_x4_classic/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 1-bit SDMMC | 7 GPIO | CW2017, BM8563, QMI8658 |
| [xteink_x4_pro](boards/xteink_x4_pro/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 1-bit SDMMC | 3 GPIO + GT911 | CW2017, BM8563, Dual frontlight |
| [eego_a4](boards/eego_a4/) | ESP32-S3 | 768 × 552 | SPI / UC8279C | Dedicated SPI | 3 GPIO + GSLX680 | CW2015, PCF8563, LM3630A |
| [lilygo_t5s3](boards/lilygo_t5s3/) | ESP32-S3 | 960 × 540 | 8-bit / ED047TC1 | Dedicated SPI | 1 GPIO + GT911 | BQ27220, PCF8563, TPS65185, PWM frontlight |
| [m5paper_s3](boards/m5paper_s3/) | ESP32-S3 | 960 × 540 | 8-bit / ED047TC1 | Dedicated SPI | GT911 | PCF8563, Battery ADC, USB detect |
| [m5paper_v11](boards/m5paper_v11/) | ESP32 | 960 × 540 | SPI / IT8951 | Shared SPI | 3 GPIO + GT911 | Battery ADC |
| [m5stack_paper_mono](boards/m5stack_paper_mono/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4-bit SDMMC | 2 GPIO + FT6336 | M5PM1, RX8130, BMI270, PMIC PWM |
| [m5stack_papercolor](boards/m5stack_papercolor/) | ESP32-S3 | 400 × 600 | SPI / ED2208 | Shared SPI | 3 GPIO | M5PM1, ES8311 |
| [metalio_eink4](boards/metalio_eink4/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 1-bit SDMMC | 2 GPIO + CST816S | BQ27220, PCF8563, SC7A20H, METALIO_MODULE |
| [read_pico](boards/read_pico/) | ESP32-S3 | 1216 × 684 | 16-bit / E0470A01 | 1-bit SDMMC | CST836U | SC7A20H, SY7636A, CW32L010 |
| [murphy_m3](boards/murphy_m3/) | ESP32-S3 | 416 × 240 | SPI / UC8253 | Disabled (conflict) | 3 GPIO + CHSC6X | ES8388, Battery ADC, PWM frontlight |
| [murphy_m4](boards/murphy_m4/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4-bit SDMMC | 3 GPIO + FT6336U | Battery ADC, Dual frontlight |
| [onepage](boards/onepage/) | ESP32-C61 | 800 × 480 | SPI / SSD1677 | Shared SPI | ADC keys + 3 GPIO | Battery ADC, USB detect |
| [picco](boards/picco/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, SSD2677 | 4-bit SDMMC | 4 GPIO + TMA525C | PCF8563, QMI8658, Battery ADC, PICCODUALLED |
| [seeed_e1001](boards/seeed_e1001/) | ESP32-S3 | 800 × 480 | SPI / UC8179 | Shared SPI | 3 GPIO | PCF8563, Battery ADC |
| [silkscreen](boards/silkscreen/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4-bit SDMMC | ADC keys + 1 GPIO | Light and battery pins unverified |
| [sticky](boards/sticky/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, SSD2677 | Shared SPI | 3 GPIO + GT911 | BQ27220, PCF8563, LSM6DS3 |
| [ws397](boards/ws397/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4-bit SDMMC | 4 GPIO | AXP2101, PCF85063, QMI8658 |

<!-- END SUPPORTED BOARDS -->

## Inspect a board

Build the [board_info example](examples/board_info/) from a checkout using the same activated shell.

```sh
cd examples/board_info
export IDF_TARGET=esp32s3
idf.py bmgr -b xteink_x4_pro
idf.py build
```

The example initializes the board, prints the EPD configuration and controller candidates, and samples the C3 key ladders. It leaves storage unmounted and does not probe or refresh the panel. Use [the configuration API](API.md) to attach a display driver and request optional devices.

## Hardware limits

- Check [Xteink wiring and power](docs/hardware.md) before using the X3 or any X4 variant. The same GPIO can hold the whole board on one model and control card power on another.
- On shared SPI, ensure both chip selects are high and bring an inserted card into SPI mode before panel traffic. OnePage shares reset and SD power. Murphy M3 storage and legacy Silkscreen light/battery conflicts remain disabled.
- GT911 uses BMGR's optional touch driver. Other touch protocols, sensors, audio and ADC calibration belong to the application.
- On [Read Pico](docs/hardware.md#read-pico), the application sends `HOST_READY` to the PMU and controls the 16-bit panel through the I/O expander. The inspection example leaves both tasks to the application.

## Development

Follow the [board layout guide](docs/BOARDS.md) and [release checklist](docs/RELEASE.md). Each profile is editable YAML under `boards/<board_id>/`. The [CI workflow](https://github.com/0x1abin/ink_boards/blob/main/.github/workflows/ci.yml) builds the example for every profile.

```sh
python -m pip install PyYAML==6.0.3
python scripts/board_pack.py
python scripts/update_supported_boards_table.py --check
python -m unittest discover -s tests -v
```

[MIT](LICENSE) © 2026 0x1abin · [Third-party notices](docs/THIRD_PARTY.md)
