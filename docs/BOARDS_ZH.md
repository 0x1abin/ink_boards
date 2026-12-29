# 板型目录与维护流程

[English](BOARDS.md) · [板型列表](../README_ZH.md) · [引脚与上电时序](READERS.md)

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
| [include/internal/](../include/internal/) | 多个板型共用的内部头文件，例如 SD 供电时序 |
| [examples/board_info/](../examples/board_info/) | 使用本地组件的板型检查示例 |
| `boards/<board_id>/Kconfig.projbuild` | 并口板定义与位宽对应的隐藏接口标识 |
| `scripts/`、`tests/` | 仓库内的板型校验、索引生成、打包检查和回归测试 |

沿用已有的 `xteink_x4` 等板名。新板名采用小写字母、数字和下划线，以字母开头，建议使用厂商和型号。不同硬件版本需要单独选板时再加后缀。BMGR 扫描本地组件时有目录深度限制，避免在 `boards/` 和板名之间增加芯片或厂商目录。README 表格将 Xteink 置顶，其余厂商按名称字母升序排列，同一厂商内按板名升序排列。

## 从旧布局切换

- Git 依赖和组件路径保持不变。X3 各批次统一选择 `xteink_x3`。直接访问板文件的脚本改用 `boards/<board_id>/`。
- 如果在自己的应用里保存过旧的生成结果，更新组件后重新运行 `idf.py bmgr -b <board_id>`，刷新引用的源码路径。手动扫描可使用 `idf.py bmgr -b xteink_x4 -c /path/to/ink_boards/boards`。
- 示例位于 [examples/board_info/](../examples/board_info/)。从这个目录执行 `idf.py bmgr -b xteink_x4` 和 `idf.py build`。

板名和字段变更见[接口迁移表](../API.md)。保留供电与总线初始化顺序，禁止按名称自动排序。并口板的 `epd.config.bus`、数据线和板级 Kconfig 位宽要一致。8 位参照 [PaperS3](../boards/m5paper_s3/)，16 位参照 [Read Pico](../boards/read_pico/)。新增芯片时同步更新组件清单的 `targets`。

## 添加板型

1. 在 `boards/` 下新建型号目录，填写三份 YAML。核对与相近型号复用的引脚、默认电平和供电顺序。添加板级默认配置，按需添加初始化代码。
2. 在[硬件说明](hardware.md)记录引脚来源和待验证项。新增设备类型时同步扩展校验脚本和示例。
3. 从仓库根目录执行下面的命令，提交配置和更新后的两份 README。CI 读取 `board` 和 `chip`，为每个型号单独构建。无需手写板型矩阵。

```sh
python -m pip install PyYAML==6.0.3
python scripts/board_pack.py
python scripts/update_supported_boards_table.py
python scripts/update_supported_boards_table.py --check
python -m unittest discover -s tests -v
```

生成文件留在应用目录，不提交到板包。编译通过后，仍需按[硬件验证清单](hardware.md#validation-checklist)检查冷启动、唤醒、存储和屏幕刷新。
