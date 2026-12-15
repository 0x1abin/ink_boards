#pragma once

#include "active_low_rail.h"
#include "gen_board_device_custom.h"

// Included by the selected S3 board only. SD power stays on until unmount.
static int sd_power_init(void *raw, int size, void **out)
{
    static ink_rail_t rail;
    const dev_custom_sd_power_config_t *cfg = raw;
    if (!cfg || size != (int)sizeof(*cfg) || cfg->peripheral_count != 1) {
        return ESP_ERR_INVALID_ARG;
    }
    return ink_rail_on(&rail, cfg->peripheral_name, cfg->off_ms, cfg->settle_ms, out);
}

CUSTOM_DEVICE_IMPLEMENT(sd_power, sd_power_init, ink_rail_off);
