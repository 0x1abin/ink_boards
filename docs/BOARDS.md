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
| [include/internal/](../include/internal/) | Internal helpers shared by boards, including SD power sequencing |
| [examples/board_info/](../examples/board_info/) | Minimal application using the local component |
| `boards/<board_id>/Kconfig.projbuild` | Hidden display capability on parallel boards |
| `scripts/`, `tests/` | Validation, index generation, packaging and regression tests in the repository |

Keep existing IDs stable. For new IDs, start with a letter and use lowercase letters, digits and underscores. Prefer a vendor and model, with a suffix when a hardware revision requires separate selection. Keep the directory flat because BMGR limits local component search depth. The README tables list Xteink first, then other manufacturers alphabetically. Each group is sorted by board ID.

## Updating a checkout

- Keep Git dependencies and component paths unchanged. Select `xteink_x3` for all X3 panels. Scripts reading individual board files now use `boards/<board_id>/`.
- Reselect the board with `idf.py bmgr -b <board_id>` to refresh generated source paths. To explicitly scan a checkout, use `idf.py bmgr -b xteink_x4 -c /path/to/ink_boards/boards`.
- Run `idf.py bmgr -b xteink_x4` and `idf.py build` from [examples/board_info/](../examples/board_info/) to build the inspection app.

See [board ID and field migrations](../API.md). Preserve peripheral and power sequencing when editing lists. Match `epd.config.bus`, the data pins and the board Kconfig to [PaperS3](../boards/m5paper_s3/) for 8-bit parallel or [Read Pico](../boards/read_pico/) for 16-bit parallel. Update the manifest targets when introducing a new chip.

## Adding a board

1. Create the model directory and its three YAML files. Check reused pins, default levels and power sequencing. Add board defaults and any required factories.
2. Record the sources and outstanding hardware checks in the [hardware notes](hardware.md). Extend validation and the example for new types of devices.
3. Run the commands below from the repository root. Commit the board and both updated indexes. CI reads the board ID and target from each manifest and builds the example separately for each model.

```sh
python -m pip install PyYAML==6.0.3
python scripts/board_pack.py
python scripts/update_supported_boards_table.py
python scripts/update_supported_boards_table.py --check
python -m unittest discover -s tests -v
```

Keep generated code in the application. After building, use the [hardware checklist](hardware.md#validation-checklist) to verify boot, wake, storage and panel operation.
