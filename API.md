# Configuration API · 配置接口

[English overview](README.md) · [中文接入](README_ZH.md) · [Example](examples/board_info/main/board_info.c)

## Initialization · 初始化

Use ESP-IDF 6.1.1, BMGR 0.7.6 and `esp-bmgr-assist==0.8.4`. Select a profile with `idf.py bmgr -b <board_id>` before building. BMGR generates a header for that profile. Initialize the board early, then read its configuration. Keep BMGR in control of bus lifetime. Check return values and handles before use.

选板后由 BMGR 生成当前板型的结构体。尽早初始化，检查返回值及关键句柄。配置指针由 BMGR 管理，应用只读使用，在反初始化前停止访问。下例按屏幕接口选择可用字段。

```c
#include "sdkconfig.h"
#include "esp_board_manager.h"
#include "gen_board_device_custom.h"
#if CONFIG_ESP_BOARD_PERIPH_SPI_SUPPORT
#include "periph_spi.h"
#endif

void app_main(void)
{
    ESP_ERROR_CHECK(esp_board_manager_init());
    void *raw = NULL;
    ESP_ERROR_CHECK(esp_board_manager_get_device_config("epd", &raw));
    const dev_custom_epd_config_t *epd = raw;
#if CONFIG_INK_BOARDS_EPD_PARALLEL_16BIT
    // Pass D0-D15 and control pins to the application driver.
    (void)epd->d15_gpio_num;
#elif CONFIG_INK_BOARDS_EPD_PARALLEL_8BIT
    // Pass D0-D7 and control pins to the application driver.
    (void)epd->d0_gpio_num;
#else
    ESP_ERROR_CHECK(esp_board_manager_get_periph_handle(epd->peripheral_name, &raw));
    const periph_spi_handle_t *spi = raw;
    // Attach an SPI device to spi->spi_port after handling shared storage.
    (void)spi->spi_port;
#endif
}
```

## Display · 屏幕

| Field | Meaning | 说明 |
| --- | --- | --- |
| `bus` | `spi`, `parallel_8bit`, `parallel_16bit` | 运行时描述。编译时用上面的宏选择可用成员 |
| `width`, `height` | Frame size in pixels | 帧宽高。M3 另有物理尺寸及旋转角度 |
| `mirror_x`, `mirror_y` | Axis flips requested by the profile | 默认不额外镜像，最终方向需实测 |
| `controller_candidates` | Array of possible controllers | 候选项，顺序不代表探测优先级 |
| SPI | `peripheral_name`, `clock_hz`, CS, DC, RST, BUSY | 使用已有 SPI 总线。GPIO 字段后缀为 `_gpio_num` |
| Parallel | D0–D7 or D0–D15, SPH, CL, LE, SPV, CKV, OE, power | 按位宽读取 `*_gpio_num`，间接供电见各板说明 |
| `pclk_hz` | Read Pico scan clock in Hz | 参考固件正常扫描时的像素时钟，供应用驱动参考 |

A GPIO value of `-1` means there is no direct GPIO for the signal. Do not drive it. BMGR infers integer widths and array lengths from YAML. Use `sizeof(epd->controller_candidates) / sizeof(epd->controller_candidates[0])` for the count. Recompile each application against its own generated header.

GPIO 值为 `-1` 时没有可直接驱动的引脚。不同板型的字段、整数宽度和数组长度可能不同，不能跨板复用结构体二进制布局。屏幕探测、BUSY 极性、波形与刷新由应用实现。

## Devices · 设备

- `fs_sdcard` — Call `esp_board_manager_init_device_by_name("fs_sdcard")` after meeting the [shared bus requirements](docs/hardware.md#storage). Close files before `esp_board_manager_deinit_device_by_name("fs_sdcard")`. 挂载点为 `/sdcard`，失败不格式化。M3 未注册此设备。
- `lcd_touch` — GT911 uses the same init/deinit calls on supported profiles. BMGR stores shifted I²C addresses. 其他触控使用 `touch` 配置，由应用提供驱动。自定义地址为 7 位。
- `epd_power` — Request and release by name only on profiles providing this device. 其他电源、共享复位及唤醒要求见[板型说明](docs/READERS.md)。
- [Read Pico](docs/hardware.md#read-pico) — `pmu`, `io_expander`, `epd_pmic`, `touch` and `imu` share `i2c_master`. The application owns the PMU handshake and display sequencing. 扩展口信号使用 Port 0 位号。应用通过 `pmu` 配置取得总线名和 7 位地址，复用 BMGR 的总线完成握手。
- `key_ladders`, `battery`, `battery_fallback` — Reuse the declared ADC unit. Raw thresholds are inclusive. 原始 ADC 上限使用 `*_max_raw`，毫伏区间用 `*_min_mv` 和 `*_max_mv`。电池分压比为 `divider_ratio`，电量计容量以 mAh 表示。

## Migration from the development tree · 开发版迁移

Update the references below, reselect the board and rebuild. For X3, run `idf.py bmgr -b xteink_x3` and then `idf.py build`. The application must identify the controller (UC8253 or UC8279D) from the hardware revision or a suitable probe. Candidate order does not indicate which controller is installed.

| Before | v0.1.0 |
| --- | --- |
| `xteink_x3_uc8279` | `xteink_x3` |
| `ci/test_app` | `examples/board_info` |
| `ci/scripts/board_pack.py` | `scripts/board_pack.py` |
| Board-name checks for parallel EPD | `CONFIG_INK_BOARDS_EPD_PARALLEL_8BIT` |
| SPI and parallel EPD | Added `bus` and common mirror fields on all profiles |
| ADC battery `channel` | `adc_channel` alongside `adc_gpio_num` |
| C3 ADC key channels only | Added `front_gpio_num` and `side_gpio_num` |
| `right_max`, `left_max`, `confirm_max`, `back_max`, `next_max`, `prev_max` | Append `_raw` to each name |
| Shared implementation headers | Private to the pack under `include/internal/` |

按表更新引用后重新选板并编译。X3 项目依次运行 `idf.py bmgr -b xteink_x3` 和 `idf.py build`。应用应根据硬件批次或探测结果确认使用 UC8253 还是 UC8279D，不能按候选顺序判断。无需手动修改生成文件。
