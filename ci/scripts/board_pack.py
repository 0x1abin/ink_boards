#!/usr/bin/env python3
"""Validate reader wiring and optionally generate each board in a fresh project."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

ROOT = Path(__file__).resolve().parents[2]
BOARDS = ROOT / "boards"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def board_dirs():
    boards = sorted(path for path in BOARDS.iterdir() if path.is_dir())
    require(boards, "no boards found")
    for board in boards:
        require(re.fullmatch(r"[a-z][a-z0-9_]*", board.name), f"invalid board ID: {board.name}")
        for name in ("board_info.yaml", "board_peripherals.yaml", "board_devices.yaml"):
            require((board / name).is_file(), f"missing {board.name}/{name}")
    for info in BOARDS.rglob("board_info.yaml"):
        require(info.parent.parent == BOARDS, f"expected boards/<board_id>/board_info.yaml: {info}")
    return boards


def records(board, kind):
    data = read(board / f"board_{kind}.yaml")[kind]
    by_name = {item["name"]: item for item in data}
    require(len(by_name) == len(data), f"duplicate {kind} name")
    return by_name


def check(board):
    info = read(board / "board_info.yaml")
    require(info["board"] == board.name, "directory and board name differ")
    require(re.fullmatch(r"esp32[a-z0-9]*", info["chip"]), f"invalid target for {board.name}")
    p = records(board, "peripherals")
    d = records(board, "devices")
    pins = {}

    def claim(pin, label):
        if pin == -1:
            return
        require(isinstance(pin, int) and pin >= 0, f"invalid pin for {label}")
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

    for name, item in d.items():
        for ref in item.get("peripherals", []):
            for key, value in ref.items():
                if key == "name" or key.endswith("_name"):
                    require(value in p, f"{name} references missing peripheral {value}")
        for dep in item.get("depends_on", []):
            require(dep in d, f"{name} references missing device {dep}")

    epd = d["epd"]
    require(epd["type"] == "custom" and epd.get("init_skip"), "panel must be passive")
    panel = epd["config"]
    require(panel["controller_candidates"] and min(panel["width"], panel["height"]) > 0, "invalid panel")
    if "d0_gpio_num" in panel:
        require(not epd.get("peripherals"), "parallel panel cannot own SPI")
        for signal in ["sph", "cl", "le", "spv", "ckv"] + [f"d{i}" for i in range(8)]:
            require(panel[signal + "_gpio_num"] >= 0, f"missing parallel signal {signal}")
    else:
        require(epd["peripherals"] == [{"name": "spi_master"}], "wrong EPD bus")
        require(panel["clock_hz"] > 0 and panel["cs_gpio_num"] >= 0, "missing panel SPI settings")
    for name, device in d.items():
        if device["type"] != "custom":
            continue
        for key, pin in device["config"].items():
            if not key.endswith("_gpio_num"):
                continue
            if (board.name, name, key) == ("onepage", "epd", "rst_gpio_num"):
                require(pin == 27 and pins[pin] == "gpio_sd_power" and panel["reset_switches_sd"],
                        "OnePage reset and SD supply must share GPIO27")
            else:
                claim(pin, f"{name}.{key}")

    sd = d.get("fs_sdcard")
    if board.name == "murphy_m3":
        require(not sd and "unverified_sd" in d, "legacy M3 SD routing conflicts with I2S and I2C")
    else:
        require(sd and sd.get("init_skip") and sd["type"] == "fs_fat", "missing or automatic SD")
        require(sd["config"]["vfs_config"]["format_if_mount_failed"] is False, "unsafe format policy")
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
        if board.name in {"xteink_x4_pro", "xteink_x4_classic", "murphy_m4"}:
            require("sd_power" in sd["depends_on"] and d["sd_power"]["init_skip"], "SD rail")
            require(p["gpio_sd_power"]["config"]["default_level"] == 1, "SD gate starts on")

    if "lcd_touch" in d:
        touch = d["lcd_touch"]
        require(touch["init_skip"], "touch requested on boot")
        if "touch_power" in d:
            require("touch_power" in touch["depends_on"], "touch sequencing")
        for key in ("rst_gpio_num", "int_gpio_num"):
            claim(touch["config"]["touch_config"][key], key)

    if info["chip"] == "esp32c3":
        # ADC1 channel n maps to GPIOn for these readers.
        keys = d["key_ladders"]["config"]
        claim(keys["front_channel"], "front ADC")
        claim(keys["side_channel"], "side ADC")
        require(sum(item["type"] == "adc" for item in p.values()) == 1, "multiple ADC1 owners")
        require(keys["front_channel"] == p["adc_keys"]["config"]["channel_id"], "front ADC")
        if "channel" in d["battery"]["config"]:
            claim(d["battery"]["config"]["channel"], "battery ADC")
        require("CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y" in
                (board / "sdkconfig.defaults.board").read_text(), "UART0 would drive panel CS")
    # Regression guards for reused pins with different electrical functions.
    expected = {
        "onepage": {11: "gpio_usb_detect", 4: "key_ladders.front_gpio_num"},
        "m5paper_v11": {35: "battery.adc_gpio_num", 39: "gpio_key_next"},
        "metalio_eink4": {46: "gpio_sd_dat3", 44: "haptic.motor_gpio_num"},
        "murphy_m4": {7: "epd.rst_gpio_num", 10: "gpio_sd_power"},
        "eego_a4": {6: "gpio_revision_gate", 4: "gpio_power_hold"},
        "xteink_x3_uc8279": {13: "gpio_sd_power", 20: "i2c_master.sda"},
        "xteink_x3": {13: "gpio_sd_power", 20: "i2c_master.sda"},
        "xteink_x4": {13: "gpio_power_hold", 20: "gpio_usb_detect"},
        "xteink_x4_pro": {5: "gpio_sd_power", 6: "epd.busy_gpio_num", 2: "gpio_touch_power"},
        "xteink_x4_classic": {6: "gpio_sd_power", 5: "gpio_key_left", 2: "gpio_key_right"},
    }
    for pin, owner in expected.get(board.name, {}).items():
        require(pins.get(pin) == owner, f"GPIO{pin} must be {owner}")
    return info, p, d


def generate(board, script, info, p, d):
    with tempfile.TemporaryDirectory(prefix="ink-") as tmp:
        app = Path(tmp) / "test_app"
        shutil.copytree(ROOT / "ci/test_app", app,
                        ignore=shutil.ignore_patterns("components", "build", "managed_components",
                                                     "dependencies.lock", "sdkconfig*"))
        manifest = app / "main/idf_component.yml"
        data = read(manifest)
        data["dependencies"]["ink_boards"]["path"] = str(ROOT)
        manifest.write_text(yaml.safe_dump(data))
        subprocess.run([sys.executable, str(script), "--project-dir", str(app),
                        "-b", board.name], check=True)
        gen = app / "components/gen_bmgr_codes"
        meta = read(gen / "gen_board_metadata.yaml")
        require((meta["board"], meta["chip"]) == (board.name, info["chip"]), "target mismatch")
        require(set(meta["devices"]) == set(d), "generated device list mismatch")
        require(set(meta["peripherals"]) == set(p), "generated peripheral list mismatch")
        require("dev_custom_epd_config_t" in (gen / "gen_board_device_custom.h").read_text(),
                "missing EPD configuration")
        require(f'CONFIG_ESP_BOARD_{board.name.upper()}=y' in
                (gen / "board_manager.defaults").read_text(), "missing Kconfig selection")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--generator", type=Path, help="path to gen_bmgr_config_codes.py")
    mode.add_argument("--matrix", action="store_true", help="print the GitHub Actions matrix as JSON")
    args = parser.parse_args()
    matrix = []
    for board in board_dirs():
        info, p, d = check(board)
        if args.generator:
            generate(board, args.generator.resolve(), info, p, d)
        if args.matrix:
            matrix.append({"board": board.name, "target": info["chip"]})
        else:
            print(f"{board.name}: {info['chip']}, {len(p)} peripherals, {len(d)} devices OK")
    if args.matrix:
        print(json.dumps({"include": matrix}))


if __name__ == "__main__":
    main()
