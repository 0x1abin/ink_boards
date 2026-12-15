#pragma once

#include <stdint.h>
#include "esp_bit_defs.h"
#include "power_device.h"
#include "driver/i2c_master.h"
#include "esp_check.h"
#include "esp_log.h"

// A short-lived control transaction on a BMGR-owned bus. No second bus driver.
typedef esp_err_t (*ink_action_t)(i2c_master_dev_handle_t, const void *, bool);

static inline esp_err_t ink_control(const char *bus_name, uint8_t addr, uint32_t hz,
                                   ink_action_t action, const void *cfg, bool enable)
{
    if (!bus_name || !action || !cfg || addr > 0x7f || !hz) {
        return ESP_ERR_INVALID_ARG;
    }
    void *bus = NULL;
    esp_err_t err = esp_board_periph_ref_handle(bus_name, &bus);
    if (err != ESP_OK) {
        return err;
    }
    i2c_device_config_t device = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = addr,
        .scl_speed_hz = hz,
    };
    i2c_master_dev_handle_t dev = NULL;
    err = i2c_master_bus_add_device(bus, &device, &dev);
    if (err == ESP_OK) {
        err = action(dev, cfg, enable);
        esp_err_t removed = i2c_master_bus_rm_device(dev);
        if (err == ESP_OK) {
            err = removed;
        }
    }
    return ink_release(bus_name, err);
}

// Register pairs on IO expanders are little endian. Modify only the owned bits.
static inline esp_err_t ink_update(i2c_master_dev_handle_t dev, uint8_t reg, int bytes,
                                   uint16_t mask, uint16_t value)
{
    if (bytes != 1 && bytes != 2) {
        return ESP_ERR_INVALID_ARG;
    }
    uint8_t data[3] = {reg, 0, 0};
    esp_err_t err = i2c_master_transmit_receive(dev, &reg, 1, data + 1, bytes, 100);
    if (err != ESP_OK) {
        return err;
    }
    uint16_t before = data[1] | ((uint16_t)data[2] << 8);
    uint16_t after = (before & ~mask) | (value & mask);
    if (after == before) {
        return ESP_OK;
    }
    data[1] = after & 0xff;
    data[2] = after >> 8;
    return i2c_master_transmit(dev, data, bytes + 1, 100);
}

// BMGR keeps the selected config alive. It uniquely identifies each rail.
#define INK_I2C_POWER(id, control)                                                    \
    static int id##_start(const dev_custom_##id##_config_t *cfg, void **out)          \
    {                                                                                \
        esp_err_t err = control(cfg, true);                                          \
        if (err == ESP_OK) {                                                         \
            *out = (void *)cfg;                                                      \
        }                                                                            \
        return err;                                                                  \
    }                                                                                \
    static int id##_off(void *cfg) { return control(cfg, false); }                    \
    INK_POWER_DEVICE(id, id##_start, id##_off)
