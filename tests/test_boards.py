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
        self.reject("read_pico", lambda d: d["pmu"].update(init_skip=False), "must be passive")

    def test_parallel_bus_width(self):
        self.reject("read_pico", lambda d: d["epd"]["config"].pop("d15_gpio_num"), "data pins")
        self.reject("read_pico", lambda d: d["epd"]["config"].update(d8_gpio_num=4), "overlaps")
        self.reject("read_pico", lambda d: d["epd"]["config"].update(d14_gpio_num=-1), "missing parallel")
        self.reject("read_pico", lambda d: d["epd"]["config"].update(cs_gpio_num=0), "inconsistent panel")
        self.reject("read_pico", lambda d: d["epd"]["config"].update(bus="parallel_8bit"), "Kconfig")
        self.reject("m5paper_s3", lambda d: d["epd"]["config"].update(d8_gpio_num=0), "data pins")
        with self.assertRaisesRegex(ValueError, "Kconfig"):
            pack.check_panel_flags("parallel_16bit", ["CONFIG_INK_BOARDS_EPD_PARALLEL_16BIT=y",
                                                       "CONFIG_INK_BOARDS_EPD_PARALLEL_8BIT=y"], built=True)

    def test_read_pico(self):
        profile = pack.check(pack.BOARDS / "read_pico")
        info, peripherals, devices = profile
        self.assertEqual(info["chip"], "esp32s3")
        self.assertEqual(peripherals["i2c_master"]["config"]["pins"], {"sda": 39, "scl": 40})
        addresses = {"io_expander": 0x24, "epd_pmic": 0x62, "pmu": 0x2A, "touch": 0x15, "imu": 0x19}
        for name, address in addresses.items():
            self.assertEqual(devices[name]["peripherals"], [{"name": "i2c_master"}])
            self.assertEqual(devices[name]["config"]["address_7bit"], address)
        panel = devices["epd"]["config"]
        self.assertEqual([panel[f"d{i}_gpio_num"] for i in range(16)], [*range(4, 19), 45])
        controls = ("le", "sph", "cl", "spv", "ckv", "oe", "power")
        self.assertEqual([panel[f"{pin}_gpio_num"] for pin in controls], [3, 46, 21, 47, 48, -1, -1])
        self.assertEqual(devices["touch"]["config"]["rst_gpio_num"], -1)
        expander = devices["io_expander"]["config"]
        bits = ("epd_mode", "epd_oe", "pmu_int", "power_up", "vcom", "power_good", "sd_cd", "touch_reset")
        self.assertEqual([expander[name] for name in bits], list(range(8)))
        slot = devices["fs_sdcard"]["config"]["sub_config"]
        self.assertEqual(slot["pins"], {"clk": 38, "cmd": 42, "d0": 44})
        for zh in (False, True):
            text = row(*profile, zh)
            self.assertIn("16-bit / E0470A01", text)
            self.assertIn("1 位 SDMMC" if zh else "1-bit SDMMC", text)
            self.assertIn("CW32L010", text)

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
