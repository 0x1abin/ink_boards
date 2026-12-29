# v0.1.0 发布检查清单

组件为 `0x1abin/ink_boards`，Git 标签为 `v0.1.0`。CI 只验证、构建并保存归档。发布由维护者手动执行。

本页的 19 个板型对应 `v0.1.0` 标签。当前源码包含第 20 个板型 `read_pico`，验证本地归档时应额外检查 16 位并口。发布新版本前同步更新版本号、板型数量及接口说明。

## 本地验证与打包

在干净的仓库根目录，使用 Python 3.12、C 编译器和独立的 Python 虚拟环境。与 ESP-IDF 的 Python 环境分开安装打包工具。

```sh
python -m pip install PyYAML==6.0.3 idf-component-manager==3.1.3
python scripts/board_pack.py
python scripts/update_supported_boards_table.py --check
python -m unittest discover -s tests -v
compote manifest lint idf_component.yml examples/board_info/main/idf_component.yml
compote component pack --name ink_boards
python scripts/check_release.py dist/ink_boards_0.1.0.tgz
(cd dist && shasum -a 256 -c ink_boards_0.1.0.tgz.sha256)
```

在激活 ESP-IDF 6.1.1 的独立终端中检查接入。Git 测试使用当前仓库 HEAD，请先确保候选改动都已提交。每次测试都会创建独立应用并对照生成结果中的板型路径。

```sh
python -m pip install esp-bmgr-assist==0.8.4
python scripts/check_consumer.py --local . --board xteink_x4
python scripts/check_consumer.py --git . --board xteink_x4_pro
python scripts/check_consumer.py --archive dist/ink_boards_0.1.0.tgz --board m5paper_s3
# 当前源码构建的本地归档
python scripts/check_consumer.py --archive dist/ink_boards_0.1.0.tgz --board read_pico
```

## 人工发布

1. 核对版本、[变更记录](../CHANGELOG.md)、许可证及[第三方声明](THIRD_PARTY.md)。确认 [CI](https://github.com/0x1abin/ink_boards/actions) 的 19 项板型构建、独立接入和归档检查全部通过。保存对应提交及最终 `ink_boards` 构件，核验其 SHA-256。不要混用不同构建的文件。
2. 在 [Registry 权限页说明](https://docs.espressif.com/projects/idf-component-manager/en/latest/publish/explanation_registry_roles.html) 所述的 Permissions 中核实 `0x1abin` 的上传权限。确认两端均未使用本版本。按[官方说明](https://docs.espressif.com/projects/idf-component-manager/en/latest/publish/how_to_upload_component.html)配置本地认证，不提交令牌。
3. 确认正式发布后，将 `v0.1.0` 标签指向通过验证的同一提交并推送。用 README 的 Git 依赖从空白应用验证标签可用。准备 GitHub Release 草稿，附上归档和校验文件。
4. 从仓库根目录执行下面的上传命令。使用已验证归档，等待 Registry 处理完成。失败时查询该版本状态，保留草稿，不覆盖已公开版本。

```sh
compote component upload --namespace 0x1abin --name ink_boards --archive dist/ink_boards_0.1.0.tgz
```

5. 在全新项目中使用 [README 的 Registry 依赖](../README_ZH.md)，不设置本地覆盖。检查能列出 19 个板型，选择并编译 X4 Pro 和 PaperS3，确认来源为 `managed_components/0x1abin__ink_boards`。再从 Registry 下载示例并独立构建，最后公开 GitHub Release。
6. 硬件状态按[真机清单](hardware.md#validation-checklist)逐板记录。只有具备对应实物测试记录时才更新验证状态。

## GitHub Release 文案

### Ink Boards v0.1.0

Choose from 19 e-paper reader profiles for ESP32, ESP32-C3, ESP32-C61 and ESP32-S3 with ESP Board Manager 0.7.6 and ESP-IDF 6.1.1. The pack includes SPI and 8-bit parallel display wiring, board-specific power sequencing, optional storage and GT911 support.

Start with the [board inspection example](https://github.com/0x1abin/ink_boards/tree/v0.1.0/examples/board_info) or add `0x1abin/ink_boards` version `0.1.0` alongside BMGR. Existing development users should review the [field changes](https://github.com/0x1abin/ink_boards/blob/v0.1.0/API.md), reselect their board and rebuild.

All 19 profiles have build coverage. Physical validation is pending. Verify your hardware revision before flashing. Applications supply panel drivers and waveforms. See [model-specific limitations](https://github.com/0x1abin/ink_boards/blob/v0.1.0/docs/READERS.md).
