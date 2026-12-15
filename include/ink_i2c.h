#pragma once

#include <stdint.h>
#include "esp_bit_defs.h"
#include "dev_custom.h"
#include "driver/i2c_master.h"
#include "esp_board_periph.h"
#include "esp_check.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "gen_board_device_custom.h"

// A short-lived control transaction on a BMGR-owned bus. No second bus driver.
typedef esp_err_t (*ink_action_t)(i2c_master_dev_handle_t, const void *, bool);

static inline esp_err_t ink_control(const char *bus_name, uint8_t addr, uint32_t hz,
                                   ink_action_t action, const void *cfg, bool enable)
{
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
    esp_err_t released = esp_board_periph_unref_handle(bus_name);
    return err == ESP_OK ? released : err;
}

// Register pairs on IO expanders are little endian. Modify only the owned bits.
static inline esp_err_t ink_update(i2c_master_dev_handle_t dev, uint8_t reg, int bytes,
                                   uint16_t mask, uint16_t value)
{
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

static inline void ink_delay(unsigned ms)
{
    vTaskDelay(pdMS_TO_TICKS(ms) + 1);
}

// BMGR keeps the selected configuration alive. Its address uniquely identifies
// each rail, even when several rails are on the same physical expander.
#define INK_POWER_DEVICE(id, control)                                                \
    static int id##_on(void *cfg, int size, void **out)                              \
    {                                                                                 \
        if (!cfg || !out || size != (int)sizeof(dev_custom_##id##_config_t)) {        \
            return ESP_ERR_INVALID_ARG;                                               \
        }                                                                             \
        esp_err_t result = control(cfg, true);                                        \
        if (result == ESP_OK) {                                                       \
            *out = cfg;                                                               \
        }                                                                             \
        return result;                                                                \
    }                                                                                 \
    static int id##_off(void *cfg) { return control(cfg, false); }                    \
    CUSTOM_DEVICE_IMPLEMENT(id, id##_on, id##_off)
