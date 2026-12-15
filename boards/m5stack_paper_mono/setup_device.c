#include "esp_board_device.h"
#include "../../include/ink_i2c.h"

typedef struct {
    int enable_bit;
    int reset_bit;
    unsigned settle_ms;
} mono_rail_t;

static esp_err_t switch_rail(i2c_master_dev_handle_t dev, const void *raw, bool on)
{
    const mono_rail_t *rail = raw;
    const uint16_t enable = BIT(rail->enable_bit);
    const uint16_t reset = rail->reset_bit < 0 ? 0 : BIT(rail->reset_bit);
    const uint16_t mask = enable | reset;
    // Set the latch first. A reset line stays low while its supply settles.
    ESP_RETURN_ON_ERROR(ink_update(dev, 0x05, 2, mask, on ? enable : 0), "mono", "latch");
    if (on) {
        ESP_RETURN_ON_ERROR(ink_update(dev, 0x13, 2, mask, 0), "mono", "drive");
        ESP_RETURN_ON_ERROR(ink_update(dev, 0x03, 2, mask, mask), "mono", "direction");
        ink_delay(rail->settle_ms);
        if (reset) {
            ESP_RETURN_ON_ERROR(ink_update(dev, 0x05, 2, reset, reset), "mono", "reset release");
            ink_delay(10);
        }
    }
    return ESP_OK;
}

static esp_err_t mono_switch(const char *name, mono_rail_t rail, bool on)
{
    void *raw = NULL;
    ESP_RETURN_ON_ERROR(esp_board_device_get_config("io_expander", &raw), "mono", "config");
    const dev_custom_io_expander_config_t *io = raw;
    void *bus = NULL;
    ESP_RETURN_ON_ERROR(esp_board_periph_ref_handle(name, &bus), "mono", "bus");
    uint8_t addr = io->address_7bit;
    esp_err_t err = i2c_master_probe(bus, addr, 100);
    if (err == ESP_ERR_NOT_FOUND) {
        addr = io->alternate_address_7bit;
        err = i2c_master_probe(bus, addr, 100);
    }
    if (err == ESP_OK) {
        err = ink_control(name, addr, io->scl_speed_hz, switch_rail, &rail, on);
    }
    esp_err_t released = esp_board_periph_unref_handle(name);
    return err == ESP_OK ? released : err;
}

#define MONO_RAIL(id)                                                                   \
    static esp_err_t id##_switch(const dev_custom_##id##_config_t *cfg, bool on)         \
    {                                                                                    \
        mono_rail_t rail = {cfg->enable_bit, cfg->reset_bit, cfg->settle_ms};             \
        return mono_switch(cfg->peripheral_name, rail, on);                              \
    }                                                                                    \
    INK_POWER_DEVICE(id, id##_switch)

MONO_RAIL(sd_power);
MONO_RAIL(epd_power);
MONO_RAIL(touch_power);
MONO_RAIL(mic_power);
