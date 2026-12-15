#pragma once

#include "power_device.h"
#include "periph_gpio.h"

// One static context per power dependency. BMGR owns the reference count.
typedef struct {
    const char *name;
    gpio_num_t pin;
} ink_rail_t;

static int ink_rail_on(ink_rail_t *rail, const char *name, int off_ms, int settle_ms, void **out)
{
    if (!rail || !out || !name || off_ms < 0 || settle_ms < 0) {
        return ESP_ERR_INVALID_ARG;
    }
    void *raw = NULL;
    esp_err_t err = esp_board_periph_ref_handle(name, &raw);
    if (err != ESP_OK) {
        return err;
    }
    const periph_gpio_handle_t *gpio = raw;
    rail->name = name;
    rail->pin = gpio->gpio_num;
    err = gpio_set_level(rail->pin, 1);
    if (err == ESP_OK) {
        err = gpio_hold_dis(rail->pin);
    }
    if (err == ESP_OK) {
        ink_wait_ms(off_ms);
        err = gpio_set_level(rail->pin, 0);
    }
    if (err != ESP_OK) {
        (void)gpio_set_level(rail->pin, 1);
        return ink_release(name, err);
    }
    ink_wait_ms(settle_ms);
    *out = rail;
    return ESP_OK;
}

static int ink_rail_off(void *handle)
{
    const ink_rail_t *rail = handle;
    if (!rail) {
        return ESP_ERR_INVALID_ARG;
    }
    esp_err_t err = gpio_set_level(rail->pin, 1);
    return err == ESP_OK ? esp_board_periph_unref_handle(rail->name) : err;
}

#define INK_ACTIVE_LOW_POWER(id)                                                     \
    static int id##_start(const dev_custom_##id##_config_t *cfg, void **out)          \
    {                                                                                \
        static ink_rail_t rail;                                                      \
        return ink_rail_on(&rail, cfg->peripheral_name, cfg->off_ms,                  \
                           cfg->settle_ms, out);                                     \
    }                                                                                \
    INK_POWER_DEVICE(id, id##_start, ink_rail_off)
