# Board layout and maintenance

[简体中文](BOARDS_ZH.md) · [Board index](../README.md) · [Wiring and power](READERS.md)

## Structure

Point the ESP-IDF component dependency at the repository root. Each selectable reader lives directly under [boards/](../boards/). For example, the [X4 Pro directory](../boards/xteink_x4_pro/), the `board` value in its manifest and the argument to `idf.py bmgr -b xteink_x4_pro` all use the same ID.

| Location | Purpose |
| --- | --- |
| Root `CMakeLists.txt` and `idf_component.yml` | One ESP-IDF component and its package contents |
| `boards/<board_id>/board_info.yaml` | Unique ID, chip, manufacturer, version and description |
| `boards/<board_id>/board_peripherals.yaml` | Pins, buses, ADC, PWM and initial levels |
| `boards/<board_id>/board_devices.yaml` | Panel, inputs, storage, sensors and dependencies |
| `boards/<board_id>/sdkconfig.defaults.board` | Board defaults such as the USB console on C3 |
| `boards/<board_id>/setup_device.c` | Optional factories compiled only for the selected model |
| [include/](../include/) | Internal helpers shared by boards, including SD power sequencing |
| [ci/test_app/](../ci/test_app/) | Minimal application using the local component |
| [ci/scripts/](../ci/scripts/) | Configuration checks, build matrix and BMGR output checks |
| [scripts/](../scripts/) | Tools to refresh the bilingual README tables |

Keep existing IDs stable. For new IDs, start with a letter and use lowercase letters, digits and underscores. Prefer a vendor and model, with a suffix when a hardware revision requires separate selection. Keep the directory flat because BMGR limits local component search depth. The indexes group entries by chip and then by board ID.

## Updating a checkout

- Keep Git dependencies, component paths and existing board IDs unchanged. Scripts reading individual board files now use `boards/<board_id>/`.
- Reselect the board with `idf.py bmgr -b <board_id>` to refresh generated source paths. To explicitly scan a checkout, use `idf.py bmgr -b xteink_x4 -c /path/to/ink_boards/boards`.
- Run `idf.py bmgr -b xteink_x4` and `idf.py build` from [ci/test_app/](../ci/test_app/) to build the inspection app.

## Adding a board

1. Create the model directory and its three YAML files. Check reused pins, default levels and power sequencing. Add board defaults and factories as needed.
2. Record the sources and outstanding hardware checks in the [hardware notes](hardware.md). Extend validation and the test app for new types of devices.
3. Run the commands below from the repository root. Commit the board and both updated indexes. CI reads the board ID and target from each manifest and builds the test app separately for each model.

```sh
python -m pip install PyYAML
python ci/scripts/board_pack.py
python scripts/update_supported_boards_table.py
python scripts/update_supported_boards_table.py --check
```

Keep generated code in the application. After building, use the [hardware checklist](hardware.md#validation-checklist) to verify boot, wake, storage and panel operation.
