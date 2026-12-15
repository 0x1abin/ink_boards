#include "../../include/internal/i2c_control.h"

static esp_err_t start_expander(i2c_master_dev_handle_t dev, const void *raw, bool enabled)
{
    const dev_custom_board_power_config_t *cfg = raw;
    const uint16_t keep = BIT(cfg->main_power) | BIT(cfg->power_pulse);
    const uint16_t screen = BIT(cfg->screen_sd);
    const uint16_t reset = BIT(cfg->touch_reset);
    const uint16_t outputs = keep | screen | reset | BIT(cfg->amp_select) | BIT(cfg->amp_enable);
    const uint16_t inputs = BIT(cfg->volume_up) | BIT(cfg->volume_down) | BIT(12);
    // Preload output latches before changing direction to avoid a shutdown pulse.
    ESP_RETURN_ON_ERROR(ink_update(dev, 2, 2, outputs, keep), "metalio", "latch");
    ESP_RETURN_ON_ERROR(ink_update(dev, 6, 2, outputs | inputs, inputs), "metalio", "direction");
    ESP_RETURN_ON_ERROR(ink_update(dev, 4, 2, inputs, 0), "metalio", "polarity");
    ESP_RETURN_ON_ERROR(ink_update(dev, 2, 2, screen, screen), "metalio", "screen/SD");
    ink_wait_ms(10);
    ESP_RETURN_ON_ERROR(ink_update(dev, 2, 2, reset, reset), "metalio", "touch release");
    ink_wait_ms(120);
    return ESP_OK;
}

static esp_err_t metalio_power(const dev_custom_board_power_config_t *cfg, bool on)
{
    // A normal deinit must never trigger the hardware power-off sequence.
    if (!on) {
        return ESP_OK;
    }
    return ink_control(cfg->peripheral_name, cfg->address_7bit, cfg->scl_speed_hz,
                       start_expander, cfg, true);
}
INK_I2C_POWER(board_power, metalio_power);
