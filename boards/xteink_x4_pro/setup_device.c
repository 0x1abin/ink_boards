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

#include "../../include/gt911_factory.h"
#endif
