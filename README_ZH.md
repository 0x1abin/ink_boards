# Ink Boards

[English](README.md) · [硬件说明与资料来源](docs/hardware.md) · [目录管理](docs/BOARDS_ZH.md) · [测试工程](ci/test_app)

Ink Boards 是面向电子纸阅读器的独立 ESP-IDF 板级组件。仓库根目录注册一个组件，参考 [Waveshare 的板包布局](https://github.com/waveshareteam/waveshare_boards)，每个型号在 `boards/<board_id>/` 维护硬件描述。应用可以自行选择墨水屏驱动、图形框架和固件。

## 板型列表

按 [20 份硬件配置](docs/READERS.md)独立选板，含 X3 的 UC8279d 版本。屏幕驱动与波形、非 GT911 的触控协议、音频编解码和传感器读数由应用提供。Murphy M3 的 SD 接线和旧版 Silkscreen 的前光、电池引脚有冲突，暂不驱动。

<!-- BEGIN SUPPORTED BOARDS -->

| 板名 | 主控 | 帧尺寸 | 屏幕接口与控制器 | 存储 | 输入 | 其他设备 |
| --- | --- | --- | --- | --- | --- | --- |
| [m5paper_v11](boards/m5paper_v11/) | ESP32 | 960 × 540 | SPI / IT8951 | 共享 SPI | 3 个 GPIO 键 + GT911 | 电池 ADC |
| [xteink_x3](boards/xteink_x3/) | ESP32-C3 | 792 × 528 | SPI / UC8253, UC8279D | 共享 SPI | ADC 按键 + 1 个 GPIO 键 | BQ27220、DS3231、QMI8658 |
| [xteink_x3_uc8279](boards/xteink_x3_uc8279/) | ESP32-C3 | 792 × 528 | SPI / UC8279D | 共享 SPI | ADC 按键 + 1 个 GPIO 键 | BQ27220、DS3231、QMI8658 |
| [xteink_x4](boards/xteink_x4/) | ESP32-C3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 共享 SPI | ADC 按键 + 1 个 GPIO 键 | 电池 ADC、USB 检测 |
| [onepage](boards/onepage/) | ESP32-C61 | 800 × 480 | SPI / SSD1677 | 共享 SPI | ADC 按键 + 3 个 GPIO 键 | 电池 ADC、USB 检测 |
| [eego_a4](boards/eego_a4/) | ESP32-S3 | 768 × 552 | SPI / UC8279C | 独立 SPI | 3 个 GPIO 键 + GSLX680 | CW2015、PCF8563、LM3630A |
| [lilygo_t5s3](boards/lilygo_t5s3/) | ESP32-S3 | 960 × 540 | 8-bit / ED047TC1 | 独立 SPI | 1 个 GPIO 键 + GT911 | BQ27220、PCF8563、PWM 前光 |
| [m5paper_s3](boards/m5paper_s3/) | ESP32-S3 | 960 × 540 | 8-bit / ED047TC1 | 独立 SPI | GT911 | PCF8563、电池 ADC、USB 检测 |
| [m5stack_paper_mono](boards/m5stack_paper_mono/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4 位 SDMMC | 2 个 GPIO 键 + FT6336 | M5PM1、RX8130、BMI270、PMIC 前光 |
| [m5stack_papercolor](boards/m5stack_papercolor/) | ESP32-S3 | 400 × 600 | SPI / ED2208 | 共享 SPI | 3 个 GPIO 键 | M5PM1、ES8311 |
| [metalio_eink4](boards/metalio_eink4/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 1 位 SDMMC | 2 个 GPIO 键 + CST816S | BQ27220、PCF8563、SC7A20H、METALIO_MODULE |
| [murphy_m3](boards/murphy_m3/) | ESP32-S3 | 416 × 240 | SPI / UC8253 | 接线冲突，停用 | 3 个 GPIO 键 + CHSC6X | ES8388、电池 ADC、PWM 前光 |
| [murphy_m4](boards/murphy_m4/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4 位 SDMMC | 3 个 GPIO 键 + FT6336U | 电池 ADC、冷暖前光 |
| [picco](boards/picco/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, SSD2677 | 4 位 SDMMC | 4 个 GPIO 键 + TMA525C | PCF8563、QMI8658、电池 ADC、PICCODUALLED |
| [seeed_e1001](boards/seeed_e1001/) | ESP32-S3 | 800 × 480 | SPI / UC8179 | 共享 SPI | 3 个 GPIO 键 | PCF8563、电池 ADC |
| [silkscreen](boards/silkscreen/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4 位 SDMMC | ADC 按键 + 1 个 GPIO 键 | 前光与电池引脚待核 |
| [sticky](boards/sticky/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, SSD2677 | 共享 SPI | 3 个 GPIO 键 + GT911 | BQ27220、PCF8563、LSM6DS3 |
| [ws397](boards/ws397/) | ESP32-S3 | 800 × 480 | SPI / SSD1677 | 4 位 SDMMC | 4 个 GPIO 键 | AXP2101、PCF85063、QMI8658 |
| [xteink_x4_classic](boards/xteink_x4_classic/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 1 位 SDMMC | 7 个 GPIO 键 | CW2017、BM8563、QMI8658 |
| [xteink_x4_pro](boards/xteink_x4_pro/) | ESP32-S3 | 800 × 480 | SPI / SSD1677, UC8179, UC8279 | 1 位 SDMMC | 3 个 GPIO 键 + GT911 | CW2017、BM8563、冷暖前光 |

<!-- END SUPPORTED BOARDS -->

[CI](.github/workflows/ci.yml) 使用 BMGR 0.7.6 和 ESP-IDF 5.5.4 为每个型号构建测试工程，硬件功能仍需真机验证。表中电量计、RTC、IMU、ADC 键值和屏幕属于可读取的硬件描述。应用负责具体驱动和校准。请按实际型号选板，尤其要区分 X4、X4 Pro 和 X4 Classic。

## 直接接入应用

建议在激活的 ESP-IDF 5.5.4 环境中开始。在应用的 `main/idf_component.yml` 中声明两个独立依赖。

```yaml
dependencies:
  espressif/esp_board_manager: "0.7.6"
  ink_boards:
    git: https://github.com/0x1abin/ink_boards.git
    version: main
```

正式构建建议用提交 SHA 固定版本。本地调试可将 `ink_boards` 下的 git 和 version 两项替换为 `path: /path/to/ink_boards`。相对路径以清单所在目录为基准。

```sh
python -m pip install esp-bmgr-assist
idf.py bmgr -l
idf.py bmgr -b xteink_x4
idf.py build
```

BMGR 根据板名生成目标芯片、Kconfig 默认值和 C 配置表。生成目录在应用的 `components/gen_bmgr_codes/`。修改 YAML 后需重新选板，并行构建时使用独立工作目录。需要手动指定板包时执行 `idf.py bmgr -b xteink_x4 -c /path/to/ink_boards/boards`。

## 运行方式

1. 启动时尽早调用 `esp_board_manager_init()` 并检查关键外设句柄。上电保持、共享 SPI 和休眠恢复规则见[硬件说明](docs/hardware.md)。
2. 通过 `esp_board_manager_get_device_config("epd", &raw)` 读取屏幕参数，将结果视为 `gen_board_device_custom.h` 中的 `const dev_custom_epd_config_t *`。SPI 屏通过 `peripheral_name` 获取总线句柄。LilyGo T5 S3 与 PaperS3 使用并口，直接读取 D0–D7 和控制信号。业务驱动仅挂载自己的 SPI 设备。
3. 根据实际批次选择屏幕控制器。`controller_candidates` 仅描述候选型号，具体探测、BUSY 时序、波形和刷新策略由屏幕驱动负责。
4. SD 卡和触控按需启用。使用 `esp_board_manager_init_device_by_name("fs_sdcard")` 挂载存储。GT911 触控使用同一接口传入 `"lcd_touch"`。应用关闭相关资源后，再调用对应的反初始化接口。挂载失败不会自动格式化。

## 本地验证

从本仓库根目录运行以下命令，可用本地板包构建[示例应用](ci/test_app/main/board_info.c)。示例打印所选板型、屏幕参数和控制器候选项，在 C3 上还会采样两组按键。默认不挂卡、不探屏、不刷新。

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

新增板型时，按[目录管理说明](docs/BOARDS_ZH.md)创建 `boards/<board_id>/`，运行 `python scripts/update_supported_boards_table.py` 更新中英文板型表。CI 从 YAML 读取板名和芯片，自动增加构建任务。
