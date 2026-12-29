# Xteink and Read Pico bring-up and wiring

[All readers and special power sequences](READERS.md)

[English overview](../README.md) · [中文接入](../README_ZH.md)

These are independent board descriptions assembled from public hardware references. They are not vendor certification. The pin maps below match this pack's initial YAML. Validate the exact hardware revision before flashing. Keep a known-good firmware backup.

## Panel and power

| Reader | SCLK / MOSI / MISO | CS / DC / RST / BUSY | Early output | Controller candidates |
| --- | --- | --- | --- | --- |
| X3 | 8 / 10 / 7 | 21 / 4 / 5 / 6 | GPIO13 high for SD | UC8253, UC8279D |
| X4 | 8 / 10 / 7 | 21 / 4 / 5 / 6 | GPIO13 high to hold battery power | SSD1677, UC8179, UC8279 |
| X4 Pro | 12 / 11 / — | 13 / 18 / 14 / 6 | GPIO1 high for peripheral power | SSD1677, UC8179, UC8279 |
| X4 Classic | 12 / 11 / — | 13 / 14 / 10 / 18 | GPIO1 high for peripheral power | SSD1677, UC8179, UC8279 |

- The first GPIO in each board's peripheral list enables its early rail. Initialize the board promptly. Applications using deep-sleep GPIO holds must restore safe output levels and release their own holds before relying on the bus. Cold boot and wake should be tested separately on battery.
- SPI2 is owned by BMGR. The EPD clock suggestion is 16 MHz with a 4096-byte bus transfer limit. On C3 the MISO line belongs to storage. Panel readback may use bidirectional MOSI. Coordinate any such probe with the SPI bus owner. Do not change the pin mux under attached devices.
- Pick the controller from verified hardware or a suitable probe. BUSY polarity, reset and waveforms vary. Screen dimensions describe the native panel, independent of the user interface orientation.
- On C3, UART0 TX conflicts with CS on GPIO21. The defaults select USB Serial/JTAG and DIO flash. Keep the bootloader configuration and flash wiring consistent with the actual module.
- This pack does not claim ownership of an application's sleep or shutdown policy. In particular, dropping GPIO13 can turn off an X4.

## Storage

`fs_sdcard` is an opt-in BMGR FAT VFS device mounted at `/sdcard`. The Xteink boards above use the standard SD frequency and disable automatic formatting. A failed mount must be handled by the application. Do not mount the same slot with multiple filesystem stacks.

**X3 and X4** share SPI2. Drive EPD CS and SD CS (GPIO12) high before any transfers. Allow the X3 SD supply to settle after power-up. With a card inserted, initialize it into SPI mode before sending the first panel transaction. Do not assume that a failed FAT mount made the bus safe for other devices. See the [ESP-IDF shared SPI initialization sequence](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32c3/api-reference/peripherals/sdspi_share.html#initialization-sequence).

**X4 Pro and Classic** use SDMMC slot 1 with CLK41, CMD42 and D0 on GPIO40. The active-low SD power gate is GPIO5 on Pro and GPIO6 on Classic. The `sd_power` dependency drives the gate high for at least 80 ms and low for at least 120 ms on first mount. It stays low while mounted. Unmounting the final reference releases the dependency and turns the rail off. Close all files first.

```c
esp_err_t err = esp_board_manager_init_device_by_name("fs_sdcard");
if (err == ESP_OK) {
    // Use /sdcard, then close every open file before unmounting.
    err = esp_board_manager_deinit_device_by_name("fs_sdcard");
}
```

## Inputs, battery and sensors

| Reader | Keys | I²C SDA / SCL | I²C devices, 7-bit addresses |
| --- | --- | --- | --- |
| X3 | ADC1 channels 1 and 2, power GPIO3 | 20 / 0 | BQ27220 0x55, DS3231-compatible RTC 0x68, QMI8658 0x6B |
| X4 | ADC1 channels 1 and 2, power GPIO3 | — | Battery on ADC1 channel 0 with nominal 2:1 divider, USB detect GPIO20 |
| X4 Pro | Previous 0, next 7, power 3 | 39 / 38 | GT911 0x5D or 0x14, CW2017 0x63, BM8563 0x51 |
| X4 Classic | Previous 0, next 7, power 3, back 9, confirm 8, left 5, right 2 | 39 / 38 | CW2017 0x63, BM8563 0x51, QMI8658 0x6B |

- Digital keys are active-low. GPIO0 on S3 is a boot strap. Do not hold that key across reset.
- On C3, `adc_keys` owns a single ADC1 oneshot handle configured for channel 1. Configure channel 2 and, on X4 only, battery channel 0 on the same handle. `key_ladders` stores inclusive upper bounds for 12-bit raw readings at 12 dB attenuation. Values above 3900 indicate idle. Validate thresholds and debounce on each batch. Do not interpret raw counts as millivolts.
- On X3, some IMU revisions may respond at 0x6A. The description provides a primary address. Confirm the device ID before using a driver.
- On S3, read GPIO21 as raw charge status. Active high is reported on Pro. Classic polarity needs verification. Leave Classic GPIO4 unassigned until its purpose is known. No fuel gauge calibration data is written by this pack.
- On Pro, GPIO2 gates touch power, GPIO4 resets GT911 and GPIO10 is its interrupt. BMGR's `lcd_touch` YAML takes **shifted** addresses 0xBA and 0x28. The factory preserves the probed address across reset. The 100 ms power-up wait is a starting value. Verify orientation and the four corners on hardware. The two PWM channels on GPIO8 and GPIO9 start at zero duty. The 25 kHz, 10-bit settings are configurable.

## Read Pico

Select `read_pico` for the MindReset ESP32-S3 board. The 1216 × 684 E0470A01 frame uses D0–D14 on GPIO4–18 in order and D15 on GPIO45. LE, SPH, CL, SPV and CKV use GPIO3, 46, 21, 47 and 48 respectively. The reference firmware uses an 18 MHz pixel clock for normal scans and rotates the image to 684 × 1216.

BMGR owns I²C0 on SDA39 and SCL40. All five devices below use 400 kHz and 7-bit addresses. The application controls them using the shared bus handle.

| Device | Address | Wiring and application responsibilities |
| --- | --- | --- |
| `pmu` CW32L010 | 0x2A | Read the identity and boot ID, send `HOST_READY` early and confirm `STATUS.power_state == RUNNING`. Read power key events and the panel's factory VCOM from the PMU. |
| `io_expander` FCA9555 | 0x24 | INT on GPIO41. Port 0 bits 0–7 are MODE, XOE, CW_INT, SY_EN, VCOM_EN, PGOOD, SD_CD and TP_RST. Bits 2, 5 and 6 are inputs (CFG0 = 0x64). |
| `epd_pmic` SY7636A | 0x62 | EN, VCOM enable and power-good use the expander. The PMIC responds only while EN is high. |
| `touch` CST836U | 0x15 | INT on GPIO43. Hold P0.7 low for 10 ms and wait 50 ms after release. The three key areas below the panel report touch coordinates. |
| `imu` SC7A20H | 0x19 | INT1 on GPIO1. The reference maps sensor axes to (−Y, −X, −Z). |

**Power sequencing.** Keep XOE, SY_EN and VCOM_EN low while setting up the expander. The application uses the unit's calibrated VCOM and enables the PMIC before waiting for PGOOD. Keep the output disabled on timeout. After PGOOD, enable VCOM before XOE. During operation, gate VCOM with scanning and allow 2 ms after re-enabling VCOM before scanning. Disable XOE before shutting down the rails. The BSP does not drive these signals.

**Storage and console.** Check active-low P0.6 before requesting `fs_sdcard`. The 1-bit SDMMC slot uses CLK38, CMD42 and D0 on GPIO44 with a 40 MHz limit. Use USB Serial/JTAG to keep UART0 off GPIO43/44. GPIO2 drives the passive buzzer.

**Pending hardware checks.** Confirm cold boot, PMU firmware and handshake timing, PGOOD, VCOM, screen orientation, touch keys and card detection on hardware. The inspection example skips the handshake. PMU firmware 1.0.8 records a timeout after 15 seconds in `BOOT_WAIT` without cutting power. Check this behavior on other revisions.

## Validation checklist

For every run, record the board ID and PCB revision, component commit, ESP-IDF and BMGR versions, panel marking and power source. Record each result as passed, failed, untested or inapplicable. Keep the boot log and the measurements with the record. Use the [per-reader notes](READERS.md) for models outside the Xteink family.

1. Confirm the chip target, console and memory options in the final sdkconfig.
2. Check boot on battery, release of the power key and wake from the intended sleep state.
3. Run the inspection example and confirm the selected board, target and frame dimensions. On SPI panels check the host and idle chip selects. For parallel panels check data order, control signals and external power sequencing.
4. For boards with storage, exercise card absence, insertion, mount failure, unmount and repeated mount cycles. On shared buses verify alternating screen updates and SD reads. Check the power gate across failures and remounts. Keep conflicting lines inactive on M3 and legacy Silkscreen.
5. Confirm panel identity, BUSY behavior, full refresh and partial refresh with the selected display driver.
6. Check every physical input, ADC thresholds, touch corners, frontlight channels, charger status and sleep current where applicable.

## Hardware references

These sources inform pin assignments and timing. They are not build dependencies.

- MindReset Read Pico [wiring and memory](https://github.com/MindReset/read_pico_firmware/blob/6a247cc94420b85c650b32a6b2c063a360070eee/README.zh-CN.md), [expander and display sequencing](https://github.com/MindReset/read_pico_firmware/blob/6a247cc94420b85c650b32a6b2c063a360070eee/components/read_pico/read_pico_board.c), [scan clock and IMU orientation](https://github.com/MindReset/read_pico_firmware/blob/6a247cc94420b85c650b32a6b2c063a360070eee/components/read_pico/read_pico_init.c), [SDMMC](https://github.com/MindReset/read_pico_firmware/blob/6a247cc94420b85c650b32a6b2c063a360070eee/components/read_pico/read_pico_sd.c) and [PMU protocol](https://github.com/MindReset/read_pico_firmware/blob/6a247cc94420b85c650b32a6b2c063a360070eee/components/read_pico_pmu/docs/llms-full_zh_cn.md).
- [CircuitPython X4 pin assignments](https://github.com/adafruit/circuitpython/blob/d1b9436ee24e35c9bb4d5981217025942b5df32f/ports/espressif/boards/xteink_x4/pins.c) and [flash settings](https://github.com/adafruit/circuitpython/blob/d1b9436ee24e35c9bb4d5981217025942b5df32f/ports/espressif/boards/xteink_x4/mpconfigboard.mk).
- [X3 teardown and wiring](https://github.com/sunwoods/Xteink-X3/blob/e0eb2d121fc086d481fb7a63fecbe0ec6d20d524/readme-img/02.jpg).
- [TuyaOpen X4 Pro wiring](https://github.com/tuya/TuyaOpen/blob/fc514df0aa350c80c99f07766ffc0d08e7749b77/boards/ESP32/XTEINK_X4_PRO/board_config.h#L29-L112) and [Classic pin map](https://github.com/developing-today/hardware-doc/blob/854ba15e4d2805022bc6f97e46053b7001d849a1/devices/xteink/x4-classic/pinouts-and-buses.md#L33-L70).
- [CrossMux build targets and memory](https://github.com/0x1abin/crossmux/blob/c2d4ad1f0a60657401ee77e64ed993562eaa3f44/platformio.ini#L568-L644).
- FreeInk hardware observations for [C3](https://github.com/Free-Ink/freeink-sdk/blob/f588436f25c226d4d9e9de53ab042d1871a885ac/libs/hardware/BoardConfig/include/BoardConfig.h#L1032-L1140), [S3](https://github.com/Free-Ink/freeink-sdk/blob/f588436f25c226d4d9e9de53ab042d1871a885ac/libs/hardware/BoardConfig/include/BoardConfig.h#L1942-L2169) and [ADC readings](https://github.com/Free-Ink/freeink-sdk/blob/f588436f25c226d4d9e9de53ab042d1871a885ac/libs/hardware/InputManager/src/InputManager.cpp#L41-L57).
