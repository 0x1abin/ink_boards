#include "driver/gpio.h"
#include "periph_gpio.h"
#include "../../include/ink_i2c.h"

static esp_err_t gate(const dev_custom_sd_power_config_t *cfg, bool on)
{
    // An older board uses this line for its ADC divider. Only a responding
    // CW2015 identifies a switched SD supply. Never pull it down on a bus error.
    bool switched = false;
    if (on) {
        void *bus = NULL;
        ESP_RETURN_ON_ERROR(esp_board_periph_ref_handle(cfg->peripheral_name, &bus), "a4", "I2C");
        esp_err_t result = i2c_master_probe(bus, cfg->probe_address_7bit, 100);
        ESP_RETURN_ON_ERROR(esp_board_periph_unref_handle(cfg->peripheral_name), "a4", "I2C release");
        if (result != ESP_OK && result != ESP_ERR_NOT_FOUND) {
            return result;
        }
        switched = result == ESP_OK;
    }
    void *handle = NULL;
    ESP_RETURN_ON_ERROR(esp_board_periph_ref_handle("gpio_revision_gate", &handle), "a4", "GPIO6");
    const periph_gpio_handle_t *gpio = handle;
    esp_err_t err = gpio_set_level(gpio->gpio_num, !switched);
    if (switched && err == ESP_OK) {
        ink_delay(cfg->settle_ms);
    }
    esp_err_t released = esp_board_periph_unref_handle("gpio_revision_gate");
    return err == ESP_OK ? released : err;
}
INK_POWER_DEVICE(sd_power, gate);
