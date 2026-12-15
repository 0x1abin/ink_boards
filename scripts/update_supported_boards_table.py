#!/usr/bin/env python3
"""Regenerate the board indexes in both READMEs from the validated board pack."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ci/scripts"))
from board_pack import board_dirs, check

START = "<!-- BEGIN SUPPORTED BOARDS -->"
END = "<!-- END SUPPORTED BOARDS -->"


def row(info, peripherals, devices, zh):
    name = info["board"]
    chip = info["chip"].upper().replace("ESP32", "ESP32-").rstrip("-")
    panel = devices["epd"]["config"]
    sd = devices.get("fs_sdcard")
    if not sd:
        storage = "接线冲突，停用" if zh else "Disabled (conflict)"
    elif "spi_card" in peripherals:
        storage = "独立 SPI" if zh else "Dedicated SPI"
    elif sd["sub_type"] == "spi":
        storage = "共享 SPI" if zh else "Shared SPI"
    else:
        width = sd["config"]["sub_config"]["bus_width"]
        storage = f"{width} 位 SDMMC" if zh else f"{width}-bit SDMMC"

    inputs = []
    buttons = sum(device["type"] == "button" for device in devices.values())
    if "key_ladders" in devices:
        inputs.append("ADC 按键" if zh else "ADC keys")
    if buttons:
        inputs.append(f"{buttons} 个 GPIO 键" if zh else f"{buttons} GPIO")
    if "lcd_touch" in devices:
        inputs.append(devices["lcd_touch"]["chip"].upper())

    if "touch" in devices:
        inputs.append(devices["touch"]["chip"].upper())

    extras = [devices[k]["chip"].upper() for k in ("battery", "rtc", "imu", "audio")
              if devices.get(k, {}).get("chip")]
    if "channel" in devices.get("battery", {}).get("config", {}):
        extras.append("电池 ADC" if zh else "Battery ADC")
    if "gpio_usb_detect" in peripherals:
        extras.append("USB 检测" if zh else "USB detect")
    if {"frontlight_cool", "frontlight_warm"} <= devices.keys():
        extras.append("冷暖前光" if zh else "Dual frontlight")
    elif "frontlight_brightness" in devices:
        extras.append("PWM 前光" if zh else "PWM frontlight")
    elif "frontlight" in devices:
        model = devices["frontlight"]["chip"]
        if model == "m5pm1":
            extras.append("PMIC 前光" if zh else "PMIC PWM")
        else:
            extras.append(model.upper())
    if "unverified_mux" in devices:
        extras.append("前光与电池引脚待核" if zh else "Light and battery pins unverified")
    display = "8-bit" if "d0_gpio_num" in panel else "SPI"
    display += " / " + ", ".join(c.upper() for c in panel["controller_candidates"])
    return " | ".join([f"[{name}](boards/{name}/)", chip, f"{panel['width']} × {panel['height']}",
                       display, storage, " + ".join(inputs) or "—", ("、" if zh else ", ").join(extras) or "—"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on outdated indexes")
    args = parser.parse_args()
    boards = [check(path) for path in board_dirs()]
    boards.sort(key=lambda board: (board[0]["chip"], board[0]["board"]))
    for filename, zh in [("README.md", False), ("README_ZH.md", True)]:
        path = ROOT / filename
        current = path.read_text(encoding="utf-8")
        if current.count(START) != 1 or current.count(END) != 1 or current.index(START) > current.index(END):
            raise SystemExit(f"Invalid table markers in {filename}")
        title = ("板名 | 主控 | 帧尺寸 | 屏幕接口与控制器 | 存储 | 输入 | 其他设备" if zh else
                 "Board ID | Target | Frame | Panel interface and controller | Card bus | Input | Other hardware")
        table = [f"| {title} |", "| --- | --- | --- | --- | --- | --- | --- |"]
        table.extend(f"| {row(*board, zh)} |" for board in boards)
        updated = (current.split(START)[0] + START + "\n\n" + "\n".join(table) +
                   "\n\n" + END + current.split(END)[1])
        if updated != current:
            if args.check:
                raise SystemExit(f"{filename} is stale. Run python scripts/update_supported_boards_table.py")
            path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
