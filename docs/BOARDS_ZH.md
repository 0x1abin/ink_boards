# 板型目录与维护流程

[English](BOARDS.md) · [板型列表](../README_ZH.md) · [引脚与上电时序](hardware.md)

## 目录约定

组件名是 `ink_boards`，依赖路径指向仓库根目录。每个可选板型直接放在 [boards/](../boards/) 下。以 [X4 Pro](../boards/xteink_x4_pro/) 为例，目录名、`board_info.yaml` 的 `board` 字段和 `idf.py bmgr -b xteink_x4_pro` 的参数一致。

| 位置 | 管理内容 |
| --- | --- |
| 根目录的 `CMakeLists.txt`、`idf_component.yml` | 注册一个 ESP-IDF 组件，声明打包范围 |
| `boards/<board_id>/board_info.yaml` | 唯一板名、芯片、厂商、版本和描述 |
| `boards/<board_id>/board_peripherals.yaml` | GPIO、总线、ADC、PWM 和初始电平 |
| `boards/<board_id>/board_devices.yaml` | 屏幕、按键、存储、传感器以及设备依赖 |
| `boards/<board_id>/sdkconfig.defaults.board` | 板级配置，例如 C3 的 USB 控制台 |
| `boards/<board_id>/setup_device.c` | 可选的板级初始化代码，仅随选中的板型编译 |
| [include/](../include/) | 多个板型共用的内部头文件，例如 SD 供电时序 |
| [ci/test_app/](../ci/test_app/) | 使用本地组件的最小测试工程 |
| [ci/scripts/](../ci/scripts/) | 校验配置、生成构建矩阵、检查 BMGR 输出 |
| [scripts/](../scripts/) | 从板型配置更新中英文 README 表格 |

沿用已有的 `xteink_x4` 等板名。新板名采用小写字母、数字和下划线，以字母开头，建议使用厂商和型号。不同硬件版本需要单独选板时再加后缀。BMGR 扫描本地组件时有目录深度限制，避免在 `boards/` 和板名之间增加芯片或厂商目录。索引按芯片和板名排序。

## 从旧布局切换

- Git 依赖、组件路径和四个选板命令保持不变。直接访问板文件的脚本改用 `boards/<board_id>/`。
- 如果在自己的应用里保存过旧的生成结果，更新组件后重新运行 `idf.py bmgr -b <board_id>`，刷新引用的源码路径。手动扫描可使用 `idf.py bmgr -b xteink_x4 -c /path/to/ink_boards/boards`。
- 原测试工程移至 [ci/test_app/](../ci/test_app/)。从这个目录执行 `idf.py bmgr -b xteink_x4` 和 `idf.py build`。

## 添加板型

1. 在 `boards/` 下新建型号目录，填写三份 YAML。核对与相近型号复用的引脚、默认电平和供电顺序。根据需要添加板级默认配置和初始化代码。
2. 在[硬件说明](hardware.md)记录引脚来源和待验证项。新增设备类型时同步扩展校验脚本和测试工程。
3. 从仓库根目录执行下面的命令，提交配置和更新后的两份 README。CI 读取 `board` 和 `chip`，为每个型号单独构建。无需手写板型矩阵。

```sh
python -m pip install PyYAML
python ci/scripts/board_pack.py
python scripts/update_supported_boards_table.py
python scripts/update_supported_boards_table.py --check
```

生成文件留在应用目录，不提交到板包。编译通过后，仍需按[硬件验证清单](hardware.md#validation-checklist)检查冷启动、唤醒、存储和屏幕刷新。
