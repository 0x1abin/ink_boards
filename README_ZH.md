# Ink Boards

[English](README.md) · [配置接口](API.md) · [板型差异](docs/READERS.md) · [变更记录](CHANGELOG.md)

Ink Boards 是面向电子纸阅读器的 ESP-IDF 组件，提供 20 份可由 [ESP Board Manager](https://github.com/espressif/esp-board-manager)（BMGR）直接选择的板级配置。选板后，应用可以获取总线、引脚、供电时序和设备配置，自行选择屏幕驱动、波形、图形库和刷新策略。

**硬件验证状态**　板型数据来自公开资料。CI 覆盖配置检查和编译，真机验证仍待完成。刷机前请核对实物版本。

## 快速接入

激活 ESP-IDF 6.1.1 环境。在应用的 `main/idf_component.yml` 中声明两个依赖。`read_pico` 在 v0.1.0 之后新增，请使用下方的本地路径接入当前源码。

```yaml
dependencies:
  espressif/esp_board_manager: "0.7.6"
  0x1abin/ink_boards: "0.1.0"
```

通过 Git 接入时，用下面的配置替换 `dependencies` 下的板包依赖。

```yaml
  ink_boards:
    git: https://github.com/0x1abin/ink_boards.git
    version: v0.1.0
```

本地开发时，将路径指向仓库根目录。相对路径以清单所在目录为起点。

```yaml
  ink_boards:
    path: /path/to/ink_boards
```

在应用根目录执行以下命令，按下表替换芯片和板名。Git 或 Registry 首次接入时，先在独立构建目录解析依赖，确保首次选板能发现板包，同时给正式构建保留板级默认配置。使用本地路径可跳过 `reconfigure` 这一步。

```sh
python -m pip install esp-bmgr-assist==0.8.4
export IDF_TARGET=esp32c3
idf.py -B build-bootstrap -D SDKCONFIG=build-bootstrap/sdkconfig reconfigure
idf.py bmgr -l
idf.py bmgr -b xteink_x4
idf.py build
```

BMGR 将选板结果、Kconfig 默认值和 C 配置表写入 `components/gen_bmgr_codes/`。更新板包或修改 YAML 后请重新选板。并行构建时各用独立的应用目录。

## 板型列表

X3 的 UC8253 和 UC8279D 批次统一选择 `xteink_x3`，由应用确定实际控制器。表中的帧尺寸可能与面板物理方向不同，适配限制见[各板上电与接线说明](docs/READERS.md)。

<!-- BEGIN SUPPORTED BOARDS -->

| 板名 | 主控 | 帧尺寸 | 屏幕接口与控制器 | 存储 | 输入 | 其他设备 |
| --- | --- | --- | --- | --- | --- | --- |
| [xteink_x3](boards/xteink_x3/) | ESP32-C3 | 792 × 528 | SPI / UC8253, UC8279D | 共享 SPI | ADC 按键 + 1 个 GPIO 键 | BQ27220、DS3231、QMI8658 |
| [xteink_x4](boards/xteink_x4/) | ESP32-C3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 共享 SPI | ADC 按键 + 1 个 GPIO 键 | 电池 ADC、USB 检测 |
| [xteink_x4_classic](boards/xteink_x4_classic/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 1 位 SDMMC | 7 个 GPIO 键 | CW2017、BM8563、QMI8658 |
| [xteink_x4_pro](boards/xteink_x4_pro/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 1 位 SDMMC | 3 个 GPIO 键 + GT911 | CW2017、BM8563、冷暖前光 |
| [eego_a4](boards/eego_a4/) | ESP32-S3 | 768 × 552 | SPI / UC8279C | 独立 SPI | 3 个 GPIO 键 + GSLX680 | CW2015、PCF8563、LM3630A |
| [lilygo_t5s3](boards/lilygo_t5s3/) | ESP32-S3 | 960 × 540 | 8-bit / ED047TC1 | 独立 SPI | 1 个 GPIO 键 + GT911 | BQ27220、PCF8563、TPS65185、PWM 前光 |
| [m5paper_s3](boards/m5paper_s3/) | ESP32-S3 | 960 × 540 | 8-bit / ED047TC1 | 独立 SPI | GT911 | PCF8563、电池 ADC、USB 检测 |
| [m5paper_v11](boards/m5paper_v11/) | ESP32 | 960 × 540 | SPI / IT8951 | 共享 SPI | 3 个 GPIO 键 + GT911 | 电池 ADC |
| [m5stack_paper_mono](boards/m5stack_paper_mono/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4 位 SDMMC | 2 个 GPIO 键 + FT6336 | M5PM1、RX8130、BMI270、PMIC 前光 |
| [m5stack_papercolor](boards/m5stack_papercolor/) | ESP32-S3 | 400 × 600 | SPI / ED2208 | 共享 SPI | 3 个 GPIO 键 | M5PM1、ES8311 |
| [metalio_eink4](boards/metalio_eink4/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 1 位 SDMMC | 2 个 GPIO 键 + CST816S | BQ27220、PCF8563、SC7A20H、METALIO_MODULE |
| [read_pico](boards/read_pico/) | ESP32-S3 | 1216 × 684 | 16-bit / E0470A01 | 1 位 SDMMC | CST836U | SC7A20H、SY7636A、CW32L010 |
| [murphy_m3](boards/murphy_m3/) | ESP32-S3 | 416 × 240 | SPI / UC8253 | 接线冲突，停用 | 3 个 GPIO 键 + CHSC6X | ES8388、电池 ADC、PWM 前光 |
| [murphy_m4](boards/murphy_m4/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4 位 SDMMC | 3 个 GPIO 键 + FT6336U | 电池 ADC、冷暖前光 |
| [onepage](boards/onepage/) | ESP32-C61 | 800 × 480 | SPI / SSD1677 | 共享 SPI | ADC 按键 + 3 个 GPIO 键 | 电池 ADC、USB 检测 |
| [picco](boards/picco/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, SSD2677 | 4 位 SDMMC | 4 个 GPIO 键 + TMA525C | PCF8563、QMI8658、电池 ADC、PICCODUALLED |
| [seeed_e1001](boards/seeed_e1001/) | ESP32-S3 | 800 × 480 | SPI / UC8179 | 共享 SPI | 3 个 GPIO 键 | PCF8563、电池 ADC |
| [silkscreen](boards/silkscreen/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4 位 SDMMC | ADC 按键 + 1 个 GPIO 键 | 前光与电池引脚待核 |
| [sticky](boards/sticky/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, SSD2677 | 共享 SPI | 3 个 GPIO 键 + GT911 | BQ27220、PCF8563、LSM6DS3 |
| [ws397](boards/ws397/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4 位 SDMMC | 4 个 GPIO 键 | AXP2101、PCF85063、QMI8658 |

<!-- END SUPPORTED BOARDS -->

## 使用示例

保持 ESP-IDF 环境已激活，从仓库根目录构建 [board_info](examples/board_info/)。

```sh
cd examples/board_info
export IDF_TARGET=esp32s3
idf.py bmgr -b xteink_x4_pro
idf.py build
```

示例初始化板级资源，打印屏幕配置和候选控制器，在 C3 上还会采样两组按键。默认不挂卡、不探屏、不刷新。[配置接口说明](API.md)介绍了如何接入显示驱动和按需初始化设备。

## 硬件限制

- X3、X4、X4 Pro 和 X4 Classic 的电源引脚用途不同，接入前请阅读[接线与供电说明](docs/hardware.md)。
- 共享 SPI 时，先将两个片选拉高。有卡时先让卡进入 SPI 模式，再访问屏幕。OnePage 的屏幕复位与 SD 供电共用引脚。Murphy M3 的存储和旧版 Silkscreen 的前光、电池冲突引脚保持停用。
- GT911 使用 BMGR 按需加载的触控驱动。其他触控协议、传感器、音频与 ADC 校准由应用负责。
- [小纸 Read Pico](docs/hardware.md#read-pico) 由应用向 PMU 发送 `HOST_READY`，并通过扩展口控制 16 位并口屏的供电。检查示例不执行这两项操作。

## 开发与维护

每个板型在 `boards/<board_id>/` 下直接维护 YAML。[CI](https://github.com/0x1abin/ink_boards/blob/main/.github/workflows/ci.yml) 按板型分别构建示例。参阅[新增板型指南](docs/BOARDS_ZH.md)和[发布检查清单](docs/RELEASE.md)。

```sh
python -m pip install PyYAML==6.0.3
python scripts/board_pack.py
python scripts/update_supported_boards_table.py --check
python -m unittest discover -s tests -v
```

[MIT](LICENSE) © 2026 0x1abin · [第三方声明](docs/THIRD_PARTY.md)
