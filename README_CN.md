# Ink Boards

[English](README.md) · [硬件说明与资料来源](docs/hardware.md) · [示例工程](examples/board_info)

Ink Boards 是面向电子纸阅读器的独立 ESP-IDF 板级组件。仓库根目录沿用乐鑫 [m5stack_boards](https://github.com/espressif/esp-board-manager/tree/main/m5stack_boards) 的组织方式。每个型号单独维护硬件描述，应用可以自行选择墨水屏驱动、图形框架和固件。

## 板型列表

| 板名 | 主控 | 屏幕原生尺寸 | 存储 | 输入 | 其他设备 |
| --- | --- | --- | --- | --- | --- |
| [xteink_x3](xteink_x3) | ESP32-C3 | 792 × 528 | 共享 SPI | 双 ADC 电阻梯、独立电源键 | BQ27220、RTC、IMU |
| [xteink_x4](xteink_x4) | ESP32-C3 | 800 × 480 | 共享 SPI | 双 ADC 电阻梯、独立电源键 | 电池 ADC、USB 检测 |
| [xteink_x4_pro](xteink_x4_pro) | ESP32-S3 | 800 × 480 | 单线 SDMMC | 3 键、GT911 | 冷暖前光、CW2017、RTC |
| [xteink_x4_classic](xteink_x4_classic) | ESP32-S3 | 800 × 480 | 单线 SDMMC | 7 键 | CW2017、RTC、IMU |

四块板均已通过 BMGR 0.7.6 配置生成，仍需真机验证。表中电量计、RTC、IMU、ADC 键值和屏幕属于可读取的硬件描述。应用负责具体驱动和校准。请按实际型号选板，尤其要区分 X4、X4 Pro 和 X4 Classic。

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

BMGR 根据板名生成目标芯片、Kconfig 默认值和 C 配置表。生成目录在应用的 `components/gen_bmgr_codes/`。修改 YAML 后需重新选板，并行构建时使用独立工作目录。需要手动指定板包时执行 `idf.py bmgr -b xteink_x4 -c /path/to/ink_boards`。

## 运行方式

1. 启动时尽早调用 `esp_board_manager_init()` 并检查关键外设句柄。上电保持、共享 SPI 和休眠恢复规则见[硬件说明](docs/hardware.md)。
2. 通过 `esp_board_manager_get_device_config("epd", &raw)` 读取屏幕参数，将结果视为 `gen_board_device_custom.h` 中的 `const dev_custom_epd_config_t *`。通过 `peripheral_name` 获取 SPI 总线句柄。业务驱动仅挂载自己的 SPI 设备。
3. 根据实际批次选择屏幕控制器。`controller_candidates` 仅描述候选型号，具体探测、BUSY 时序、波形和刷新策略由屏幕驱动负责。
4. SD 卡和触控按需启用。使用 `esp_board_manager_init_device_by_name("fs_sdcard")` 挂载存储。X4 Pro 触控使用同一接口传入 `"lcd_touch"`。应用关闭相关资源后，再调用对应的反初始化接口。挂载失败不会自动格式化。

## 本地验证

从本仓库根目录运行以下命令，可用本地板包构建[示例应用](examples/board_info/main/board_info.c)。示例打印所选板型、屏幕参数和控制器候选项，在 C3 上还会采样两组按键。默认不挂卡、不探屏、不刷新。

```sh
python -m pip install PyYAML esp-bmgr-assist
python tools/check_boards.py
cd examples/board_info
idf.py bmgr -b xteink_x4_pro
idf.py build
cd ../..
python tools/check_boards.py --generator examples/board_info/managed_components/espressif__esp_board_manager/gen_bmgr_config_codes.py
```

新增板型时，在仓库根目录创建与板名相同的子目录。分别维护 `board_info.yaml`、`board_peripherals.yaml`、`board_devices.yaml` 和 `sdkconfig.defaults.board`。需要专用初始化时增加 `setup_device.c`。请注明引脚来源、待验证项和上电顺序。生成文件不入库。
