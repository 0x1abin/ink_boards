#include "../../include/internal/i2c_control.h"

static esp_err_t switch_panel(i2c_master_dev_handle_t dev, const void *raw, bool on)
{
    const dev_custom_epd_power_config_t *cfg = raw;
    if (cfg->aldo != 3 || cfg->millivolts != 3300) {
        return ESP_ERR_INVALID_ARG;
    }
    if (on) {
        ESP_RETURN_ON_ERROR(ink_update(dev, 0x94, 1, 0x1f, (cfg->millivolts - 500) / 100),
                            "ws397", "ALDO3 voltage");
    }
    ESP_RETURN_ON_ERROR(ink_update(dev, 0x90, 1, 4, on ? 4 : 0), "ws397", "ALDO3 enable");
    if (on) {
        ink_wait_ms(100);
    }
    return ESP_OK;
}

static esp_err_t axp_power(const dev_custom_epd_power_config_t *cfg, bool on)
{
    return ink_control(cfg->peripheral_name, cfg->address_7bit, cfg->scl_speed_hz,
                       switch_panel, cfg, on);
}
INK_I2C_POWER(epd_power, axp_power);
