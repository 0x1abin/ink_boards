#include "../../include/xteink_sd_power.h"

#if __has_include("esp_lcd_touch_gt911.h")
#include "esp_board_device.h"
#include "esp_lcd_touch_gt911.h"

static int touch_power_init(void *raw, int size, void **out)
{
    static ink_rail_t rail;
    const dev_custom_touch_power_config_t *cfg = raw;
    if (!cfg || size != (int)sizeof(*cfg) || cfg->peripheral_count != 1) {
        return ESP_ERR_INVALID_ARG;
    }
    return ink_rail_on(&rail, cfg->peripheral_name, cfg->off_ms, cfg->settle_ms, out);
}

CUSTOM_DEVICE_IMPLEMENT(touch_power, touch_power_init, ink_rail_off);

// BMGR creates the I2C panel IO before calling this board-specific factory.
__attribute__((weak)) esp_err_t lcd_touch_factory_entry_t(
    esp_lcd_panel_io_handle_t io, const esp_lcd_touch_config_t *cfg,
    esp_lcd_touch_handle_t *out)
{
    // Preserve the address BMGR probed when the driver resets and straps INT.
    uint16_t shifted = 0;
    esp_err_t err = esp_board_device_get_i2c_effective_addr("lcd_touch", &shifted);
    if (err != ESP_OK) {
        return err;
    }
    static esp_lcd_touch_io_gt911_config_t gt911;
    gt911.dev_addr = (uint8_t)(shifted >> 1);
    esp_lcd_touch_config_t local = *cfg;
    local.driver_data = &gt911;
    return esp_lcd_touch_new_i2c_gt911(io, &local, out);
}
#endif
