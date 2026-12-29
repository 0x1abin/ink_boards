#!/usr/bin/env python3
"""Validate reader wiring and optionally generate each board in a fresh project."""
import argparse
from graphlib import TopologicalSorter
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

ROOT = Path(__file__).resolve().parents[1]
BOARDS = ROOT / "boards"
PARALLEL_WIDTHS = {"parallel_8bit": 8, "parallel_16bit": 16}
# These profiles use the same active-low gate and power-cycle timings.
ACTIVE_LOW_SD = {"xteink_x4_pro", "xteink_x4_classic", "murphy_m4"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            name = self.construct_object(key)
            require(name not in seen, f"duplicate key {name!r} at {key.start_mark}")
            seen.add(name)
        return super().construct_mapping(node, deep)


def read(path):
    with path.open(encoding="utf-8") as stream:
        return yaml.load(stream, Loader=UniqueLoader)


def board_dirs():
    boards = sorted(path for path in BOARDS.iterdir() if path.is_dir())
    require(boards, "no boards found")
    for board in boards:
        require(re.fullmatch(r"[a-z][a-z0-9_]*", board.name), f"invalid board ID: {board.name}")
        for name in ("board_info.yaml", "board_peripherals.yaml", "board_devices.yaml", "sdkconfig.defaults.board"):
            require((board / name).is_file(), f"missing {board.name}/{name}")
    for info in BOARDS.rglob("board_info.yaml"):
        require(info.parent.parent == BOARDS, f"expected boards/<board_id>/board_info.yaml: {info}")
    return boards


def records(board, kind):
    data = read(board / f"board_{kind}.yaml")[kind]
    by_name = {item["name"]: item for item in data}
    require(len(by_name) == len(data), f"duplicate {kind} name")
    return by_name


def check_references(p, d):
    for name, item in d.items():
        for ref in item.get("peripherals", []):
            for key, value in ref.items():
                if key == "name" or key.endswith("_name"):
                    require(value in p, f"{name} references missing peripheral {value}")
                    if key != "name":
                        require(p[value]["type"] == key.removesuffix("_name"),
                                f"{name} has wrong peripheral type for {key}")
        if item["type"] == "power_ctrl" and item["sub_type"] == "gpio":
            rail = item["peripherals"][0]
            cfg = p[rail["gpio_name"]]["config"]
            if not item.get("init_skip"):
                require(cfg["default_level"] == rail["active_level"], f"{name} starts inactive")
        for dep in item.get("depends_on", []):
            require(dep in d, f"{name} references missing device {dep}")

        for key, value in item.get("config", {}).items():
            if key.endswith("_peripheral"):
                require(value in p and p[value]["type"] == "gpio", f"invalid GPIO reference {value}")
            if key.endswith("address_7bit"):
                require(type(value) is int and 0 < value <= 127, f"invalid address for {name}")
    TopologicalSorter({k: v.get("depends_on", []) for k, v in d.items()}).prepare()


def check_panel_flags(bus, lines, *, built=False):
    for interface, width in PARALLEL_WIDTHS.items():
        symbol = f"INK_BOARDS_EPD_PARALLEL_{width}BIT"
        flag = f"CONFIG_{symbol}=y" if built else f"config {symbol}"
        require((flag in lines) == (bus == interface), f"{bus} and Kconfig disagree on {symbol}")


def check_panel(board, epd):
    require(epd["type"] == "custom" and epd.get("init_skip"), "panel must be passive")
    panel = epd["config"]
    require(panel["controller_candidates"] and min(panel["width"], panel["height"]) > 0, "invalid panel")
    require(isinstance(panel["controller_candidates"], list) and
            all(isinstance(x, str) and x for x in panel["controller_candidates"]), "bad candidates")
    if board.name == "xteink_x3":
        require(panel["controller_candidates"] == ["uc8253", "uc8279d"], "X3 requires UC8253 and UC8279D")
    require(all(type(panel[k]) is bool for k in ("mirror_x", "mirror_y")), "bad mirror flags")
    bus = panel["bus"]
    require(bus == "spi" or bus in PARALLEL_WIDTHS, "unknown panel bus")
    width = PARALLEL_WIDTHS.get(bus, 0)
    kconfig = board / "Kconfig.projbuild"
    check_panel_flags(bus, kconfig.read_text().splitlines() if kconfig.exists() else [])
    spi_keys = {"cs_gpio_num", "dc_gpio_num", "busy_gpio_num", "rst_gpio_num", "clock_hz"}
    controls = {"sph_gpio_num", "cl_gpio_num", "le_gpio_num", "spv_gpio_num", "ckv_gpio_num"}
    parallel_keys = controls | {"oe_gpio_num", "power_gpio_num"}
    data = {f"d{i}_gpio_num" for i in range(width)}
    require({k for k in panel if re.fullmatch(r"d\d+_gpio_num", k)} == data,
            f"data pins do not match {bus}")
    required, forbidden = (parallel_keys, spi_keys) if width else (spi_keys, parallel_keys)
    require(required <= panel.keys() and forbidden.isdisjoint(panel), "inconsistent panel signals")
    if width:
        require(not epd.get("peripherals"), "parallel panel cannot own SPI")
        for signal in controls | data:
            require(panel[signal] >= 0, f"missing parallel signal {signal}")
    else:
        require(epd["peripherals"] == [{"name": "spi_master"}], "wrong EPD bus")
        require(panel["clock_hz"] > 0 and panel["cs_gpio_num"] >= 0, "missing panel SPI settings")


def check_storage(board, p, d, claim):
    panel = d["epd"]["config"]
    if board.name == "silkscreen":
        require(d["unverified_mux"].get("init_skip") is True and
                (panel["dc_gpio_num"], panel["rst_gpio_num"]) == (4, 5) and
                not any(n.startswith(("battery", "frontlight")) for n in d), "Silkscreen pin conflict")
    sd = d.get("fs_sdcard")
    if board.name == "murphy_m3":
        require(not sd and d["unverified_sd"].get("init_skip") is True, "legacy M3 SD routing conflicts with I2S and I2C")
    else:
        require(sd and sd.get("init_skip") and sd["type"] == "fs_fat", "missing or automatic SD")
        require(sd["config"]["vfs_config"]["format_if_mount_failed"] is False, "unsafe format policy")
        require(sd["config"]["mount_point"] == "/sdcard", "wrong mount point")
        if board.name == "metalio_eink4":
            require("board_power" in sd.get("depends_on", []) and
                    d["board_power"]["init_skip"] is False, "missing expander power")
        if board.name in ACTIVE_LOW_SD or board.name in {"eego_a4", "m5stack_paper_mono"}:
            require("sd_power" in sd.get("depends_on", []) and
                    d["sd_power"].get("init_skip") is True, "missing SD power dependency")
        slot = sd["config"]["sub_config"]
        if sd["sub_type"] == "spi":
            claim(slot["cs_gpio_num"], "SD CS")
            host = "spi_card" if "spi_card" in p else "spi_master"
            require(sd["peripherals"] == [{"spi_name": host}], "wrong SD bus")
            require(p[host]["config"]["spi_bus_config"]["miso_io_num"] >= 0, "missing SD MISO")
        elif sd["sub_type"] == "sdmmc":
            width = slot["bus_width"]
            require(width in (1, 4), "wrong SDMMC width")
            required = {"clk", "cmd"} | {f"d{i}" for i in range(width)}
            require(set(slot["pins"]) == required, "SDMMC bus width and pins disagree")
            for key, pin in slot["pins"].items():
                require(pin >= 0, "invalid SDMMC pin")
                claim(pin, f"sdmmc.{key}")
        else:
            raise ValueError("unknown SD transport")
        if board.name in ACTIVE_LOW_SD:
            require(d["sd_power"]["config"] == {"off_ms": 80, "settle_ms": 120}, "SD timing")
            require(p["gpio_sd_power"]["config"]["default_level"] == 1, "SD gate starts on")


def check(board):
    info = read(board / "board_info.yaml")
    require(info["board"] == board.name, "directory and board name differ")
    require(re.fullmatch(r"esp32[a-z0-9]*", info["chip"]), f"invalid target for {board.name}")
    p = records(board, "peripherals")
    d = records(board, "devices")
    pins = {}

    def claim(pin, label):
        require(type(pin) is int, f"invalid pin for {label}")
        if pin == -1:
            return
        require(pin >= 0, f"invalid pin for {label}")
        require(pin not in pins, f"GPIO{pin}: {label} overlaps {pins.get(pin)}")
        pins[pin] = label

    for name, item in p.items():
        kind = item["type"]
        cfg = item["config"]
        if kind == "gpio":
            claim(cfg["pin"], name)
        elif kind == "spi":
            for key, pin in cfg["spi_bus_config"].items():
                if key.endswith("_io_num"):
                    claim(pin, f"{name}.{key}")
        elif kind == "i2c":
            for key, pin in cfg["pins"].items():
                claim(pin, f"{name}.{key}")
        elif kind == "ledc":
            claim(cfg["gpio_num"], name)

    check_references(p, d)
    check_panel(board, d["epd"])
    panel = d["epd"]["config"]
    for name, device in d.items():
        if device["type"] != "custom":
            continue
        for key, pin in device["config"].items():
            if not key.endswith("_gpio_num"):
                continue
            if (board.name, name, key) == ("onepage", "epd", "rst_gpio_num"):
                require(pin == 27 and pins.get(pin) == "gpio_sd_power" and panel["reset_switches_sd"],
                        "OnePage reset and SD supply must share GPIO27")
            else:
                claim(pin, f"{name}.{key}")

    check_storage(board, p, d, claim)
    if "lcd_touch" in d:
        touch = d["lcd_touch"]
        require(touch["init_skip"], "touch requested on boot")
        require(touch["peripherals"][0]["i2c_addr"] == [0xba, 0x28], "expected shifted GT911 addresses")
        require("espressif/esp_lcd_touch_gt911" in touch["dependencies"], "missing GT911 driver")
        if "touch_power" in d:
            require("touch_power" in touch["depends_on"], "touch sequencing")
        for key in ("rst_gpio_num", "int_gpio_num"):
            claim(touch["config"]["touch_config"][key], key)

    if "gpio_power_hold" in p:
        require(next(iter(p)) == "gpio_power_hold" and
                p["gpio_power_hold"]["config"]["default_level"] == 1, "power hold must come first")
    if board.name == "xteink_x4_pro":
        require(p["gpio_touch_power"]["config"]["default_level"] == 1 and
                d["touch_power"]["config"] == {"off_ms": 0, "settle_ms": 100}, "touch power timing")
    if board.name == "read_pico":
        defaults = (board / "sdkconfig.defaults.board").read_text().splitlines()
        require("CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y" in defaults, "UART0 overlaps touch and SD")
        require(all(device.get("init_skip") is True for device in d.values()), "Read Pico devices must be passive")
    if info["chip"] == "esp32c3":
        # ADC1 channel n maps to GPIOn for these readers.
        keys = d["key_ladders"]["config"]
        for row in ("front", "side"):
            require(keys[row + "_channel"] == keys[row + "_gpio_num"], "C3 ADC pin mismatch")
        require(sum(item["type"] == "adc" for item in p.values()) == 1, "multiple ADC1 owners")
        require(keys["front_channel"] == p["adc_keys"]["config"]["channel_id"], "front ADC")
        if board.name == "xteink_x4":
            battery = d["battery"]["config"]
            require(battery["adc_gpio_num"] == battery["adc_channel"] == 0, "X4 battery ADC")
        require("CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y" in
                (board / "sdkconfig.defaults.board").read_text(), "UART0 would drive panel CS")
    # Regression guards for reused pins with different electrical functions.
    expected = {
        "onepage": {11: "gpio_usb_detect", 4: "key_ladders.front_gpio_num"},
        "m5paper_v11": {35: "battery.adc_gpio_num", 39: "gpio_key_next"},
        "metalio_eink4": {46: "gpio_sd_dat3", 44: "haptic.motor_gpio_num"},
        "read_pico": {2: "buzzer.pwm_gpio_num", 43: "touch.irq_gpio_num",
                      44: "sdmmc.d0", 45: "epd.d15_gpio_num"},
        "murphy_m4": {7: "epd.rst_gpio_num", 10: "gpio_sd_power"},
        "eego_a4": {6: "gpio_revision_gate", 4: "gpio_power_hold"},
        "xteink_x3": {13: "gpio_sd_power", 20: "i2c_master.sda"},
        "xteink_x4": {13: "gpio_power_hold", 20: "gpio_usb_detect"},
        "xteink_x4_pro": {5: "gpio_sd_power", 6: "epd.busy_gpio_num", 2: "gpio_touch_power"},
        "xteink_x4_classic": {6: "gpio_sd_power", 5: "gpio_key_left", 2: "gpio_key_right"},
    }
    for pin, owner in expected.get(board.name, {}).items():
        require(pins.get(pin) == owner, f"GPIO{pin} must be {owner}")
    return info, p, d


def catalog():
    result = {}
    for board in board_dirs():
        try:
            result[board.name] = check(board)
        except (KeyError, ValueError, TypeError, yaml.YAMLError) as error:
            raise ValueError(f"{board.name}: {error}") from error
    targets = set(read(ROOT / "idf_component.yml")["targets"])
    require(targets == {info["chip"] for info, _, _ in result.values()}, "manifest targets mismatch")
    return result


def verify(app, pack, info, p, d, *, built):
    name = info["board"]
    gen = app / "components/gen_bmgr_codes"
    meta = read(gen / "gen_board_metadata.yaml")
    require((meta["board"], meta["chip"]) == (name, info["chip"]), "target mismatch")
    require(Path(meta["board_path"]).resolve() == (pack / "boards" / name).resolve(),
            f"unexpected board source: {meta['board_path']}")
    for kind, records in [("devices", d), ("peripherals", p)]:
        require({k: v["type"] for k, v in meta[kind].items()} ==
                {k: v["type"] for k, v in records.items()}, f"generated {kind} mismatch")
    header = (gen / "gen_board_device_custom.h").read_text()
    for key, device in d.items():
        if device["type"] != "custom":
            continue
        end = "} dev_custom_" + key + "_config_t;"
        require(end in header, f"missing {key} config")
        fields = header.split(end)[0].rsplit("typedef struct {", 1)[-1]
        for field in device["config"]:
            require(re.search(rf"\b{field}(?:\[\d+\])?;", fields), f"missing {key}.{field}")
    deps = read(gen / "idf_component.yml") or {}
    require(("espressif/esp_lcd_touch_gt911" in (deps.get("dependencies") or {})) ==
            ("lcd_touch" in d), "incorrect GT911 dependency")
    bus = d["epd"]["config"]["bus"]
    check_panel_flags(bus, (gen / "Kconfig.projbuild").read_text().splitlines())
    expected = {f'CONFIG_IDF_TARGET="{info["chip"]}"', f"CONFIG_ESP_BOARD_{name.upper()}=y",
                f'CONFIG_ESP_BOARD_NAME="{name}"'}
    require(expected.issubset((gen / "board_manager.defaults").read_text().splitlines()), "selection defaults")
    if built:
        config = (app / "sdkconfig").read_text().splitlines()
        require(expected.issubset(config), "built target or board mismatch")
        check_panel_flags(bus, config, built=True)
        if name == "read_pico":
            require("CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y" in config, "UART0 overlaps touch and SD")


def generate(script, profile):
    with tempfile.TemporaryDirectory(prefix="ink-") as tmp:
        app = Path(tmp) / "board_info"
        shutil.copytree(ROOT / "examples/board_info", app,
                        ignore=shutil.ignore_patterns("components", "build*", "managed_components",
                                                     "dependencies.lock", "sdkconfig*"))
        manifest = app / "main/idf_component.yml"
        data = read(manifest)
        data["dependencies"]["0x1abin/ink_boards"]["override_path"] = str(ROOT)
        manifest.write_text(yaml.safe_dump(data))
        subprocess.run([sys.executable, str(script), "--project-dir", str(app),
                        "-b", profile[0]["board"]], check=True)
        verify(app, ROOT, *profile, built=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--generator", type=Path, help="path to gen_bmgr_config_codes.py")
    mode.add_argument("--matrix", action="store_true", help="print the GitHub Actions matrix")
    mode.add_argument("--built", nargs=3, metavar=("BOARD", "APP", "PACK"),
                      help="verify an existing build and its board source")
    args = parser.parse_args()
    profiles = catalog()
    if args.built:
        name, app, pack = args.built
        verify(Path(app), Path(pack), *profiles[name], built=True)
    elif args.matrix:
        print(json.dumps({"include": [{"board": name, "target": info["chip"]}
                                      for name, (info, _, _) in profiles.items()]}))
    else:
        for name, profile in profiles.items():
            if args.generator:
                generate(args.generator.resolve(), profile)
            print(f"{name}: {profile[0]['chip']} OK")


if __name__ == "__main__":
    main()
