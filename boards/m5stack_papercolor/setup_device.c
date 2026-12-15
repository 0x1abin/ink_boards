#include "../../include/internal/i2c_control.h"

static esp_err_t switch_panel(i2c_master_dev_handle_t dev, const void *raw, bool on)
{
    // PM1 GPIO0 supplies ED2208. Leave unrelated charger and button policy alone.
    if (on) {
        ESP_RETURN_ON_ERROR(ink_update(dev, 0x16, 1, 1, 0), "papercolor", "GPIO function");
        ESP_RETURN_ON_ERROR(ink_update(dev, 0x13, 1, 1, 0), "papercolor", "push-pull");
        ESP_RETURN_ON_ERROR(ink_update(dev, 0x10, 1, 1, 1), "papercolor", "output");
    }
    return ink_update(dev, 0x11, 1, 1, on);
}

static esp_err_t pm1_power(const dev_custom_epd_power_config_t *cfg, bool on)
{
    return ink_control(cfg->peripheral_name, cfg->address_7bit, cfg->scl_speed_hz,
                       switch_panel, cfg, on);
}
INK_I2C_POWER(epd_power, pm1_power);
