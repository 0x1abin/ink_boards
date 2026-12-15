#pragma once

#include <stdbool.h>
#include "dev_custom.h"
#include "esp_board_periph.h"
#include "gen_board_device_custom.h"
#include "delay.h"

// All custom rails in this pack reference exactly one BMGR peripheral.
#define INK_POWER_DEVICE(id, start, stop)                                            \
    static int id##_on(void *raw, int size, void **out)                              \
    {                                                                                \
        const dev_custom_##id##_config_t *cfg = raw;                                 \
        if (!cfg || !out || size != (int)sizeof(*cfg) ||                             \
            cfg->peripheral_count != 1 || !cfg->peripheral_name) {                   \
            return ESP_ERR_INVALID_ARG;                                              \
        }                                                                            \
        *out = NULL;                                                                 \
        return start(cfg, out);                                                      \
    }                                                                                \
    CUSTOM_DEVICE_IMPLEMENT(id, id##_on, stop)

// Preserve the original failure when cleanup also fails.
static inline esp_err_t ink_release(const char *name, esp_err_t result)
{
    esp_err_t released = esp_board_periph_unref_handle(name);
    return result == ESP_OK ? released : result;
}
