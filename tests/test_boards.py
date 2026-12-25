"""Exercise the real board files, mutating only temporary copies."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import board_pack as pack
from update_supported_boards_table import row


class Boards(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)

    def reject(self, name, change, error, kind="devices"):
        board = self.directory / name
        shutil.copytree(pack.BOARDS / name, board, dirs_exist_ok=True)
        file = board / f"board_{kind}.yaml"
        data = pack.read(file)
        change({d["name"]: d for d in data[kind]})
        file.write_text(yaml.safe_dump(data, sort_keys=False))
        with self.assertRaisesRegex(ValueError, error):
            pack.check(board)

    def test_duplicate_key(self):
        path = self.directory / "board_info.yaml"
        path.write_text("board: a\nboard: b\n")
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            pack.read(path)

    def test_dependencies(self):
        self.reject("xteink_x4", lambda d: d["epd"].update(depends_on=["missing"]), "missing device")
        self.reject("xteink_x4_pro", lambda d: d["sd_power"].update(depends_on=["fs_sdcard"]), "cycle")
        self.reject("sticky", lambda d: d["epd"]["config"].update(power_peripheral="bad"), "GPIO reference")
        self.reject("eego_a4", lambda d: d["fs_sdcard"].pop("depends_on"), "SD power")

    def test_pin_and_bus(self):
        self.reject("xteink_x4", lambda d: d["epd"]["config"].update(cs_gpio_num=1), "overlaps")
        self.reject("onepage", lambda d: d["epd"]["config"].update(rst_gpio_num=1), "GPIO27")
        self.reject("m5paper_s3", lambda d: d["epd"]["config"].update(bus="spi"), "Kconfig")
        self.reject("sticky", lambda d: d["lcd_touch"]["peripherals"][0].update(i2c_addr=[93, 20]),
                    "shifted GT911")

    def test_passive_defaults(self):
        self.reject("murphy_m3", lambda d: d["unverified_sd"].update(init_skip=False), "legacy M3")
        self.reject("silkscreen", lambda d: d["unverified_mux"].update(init_skip=False), "Silkscreen")
        self.reject("xteink_x4", lambda d: d["fs_sdcard"]["config"]["vfs_config"].update(
            format_if_mount_failed=True), "format policy")

    def test_x3_controller_candidates(self):
        for missing in ("uc8253", "uc8279d"):
            with self.subTest(missing=missing):
                self.reject("xteink_x3", lambda d: d["epd"]["config"]["controller_candidates"].remove(missing),
                            "X3 requires UC8253 and UC8279D")

    def test_active_low_sd(self):
        for name in ("murphy_m4", "xteink_x4_pro", "xteink_x4_classic"):
            with self.subTest(board=name):
                self.reject(name, lambda d: d["fs_sdcard"].pop("depends_on"), "SD power")
                self.reject(name, lambda d: d["sd_power"]["config"].update(off_ms=0), "SD timing")
                self.reject(name, lambda p: p["gpio_sd_power"]["config"].update(default_level=0),
                            "SD gate", "peripherals")

    def test_display_power_in_table(self):
        profile = pack.check(pack.BOARDS / "lilygo_t5s3")
        for zh in (False, True):
            text = row(*profile, zh)
            self.assertIn("TPS65185", text)
            self.assertIn("GT911", text)

    def test_power_helpers(self):
        # The host test supplies the types and operations used from these IDF headers.
        for header in ("dev_custom.h", "esp_board_periph.h", "gen_board_device_custom.h",
                       "freertos/FreeRTOS.h", "freertos/task.h", "periph_gpio.h", "esp_bit_defs.h",
                       "driver/i2c_master.h", "esp_check.h", "esp_log.h"):
            path = self.directory / header
            path.parent.mkdir(exist_ok=True)
            path.touch()
        exe = self.directory / "test_power"
        for hz in (100, 128, 1000):
            with self.subTest(hz=hz):
                subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", f"-DconfigTICK_RATE_HZ={hz}",
                                "-I", self.directory, "-I", ROOT / "include/internal",
                                ROOT / "tests/power.c", "-o", exe], check=True)
                subprocess.run([exe], check=True)


if __name__ == "__main__":
    unittest.main()
