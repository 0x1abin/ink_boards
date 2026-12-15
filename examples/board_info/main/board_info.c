#include <inttypes.h>
#include <stddef.h>
#include "sdkconfig.h"
#include "driver/gpio.h"
#include "esp_board_manager.h"
#include "esp_log.h"
#include "gen_board_device_custom.h"
#include "periph_spi.h"
#if CONFIG_IDF_TARGET_ESP32C3
#include "dev_fs_fat.h"
#include "periph_adc.h"
#endif

static const char *TAG = "ink_boards";

static void idle_high(gpio_num_t pin)
{
    ESP_ERROR_CHECK(gpio_set_level(pin, 1));
    ESP_ERROR_CHECK(gpio_set_direction(pin, GPIO_MODE_OUTPUT));
    ESP_ERROR_CHECK(gpio_hold_dis(pin));
}

#if CONFIG_IDF_TARGET_ESP32C3
static void sample_keys(void)
{
    void *raw = NULL;
    ESP_ERROR_CHECK(esp_board_manager_get_device_config("key_ladders", &raw));
    const dev_custom_key_ladders_config_t *keys = raw;
    ESP_ERROR_CHECK(esp_board_manager_get_periph_handle(keys->peripheral_name, &raw));
    const periph_adc_handle_t *adc = raw;
    ESP_ERROR_CHECK(esp_board_manager_get_periph_config(keys->peripheral_name, &raw));
    const periph_adc_config_t *cfg = raw;
    // GPIO1 was configured by BMGR. GPIO2 uses the same ADC1 unit.
    ESP_ERROR_CHECK(adc_oneshot_config_channel(adc->oneshot, keys->side_channel,
                                              &cfg->cfg.oneshot.chan_cfg));
    int front, side;
    ESP_ERROR_CHECK(adc_oneshot_read(adc->oneshot, keys->front_channel, &front));
    ESP_ERROR_CHECK(adc_oneshot_read(adc->oneshot, keys->side_channel, &side));
    ESP_LOGI(TAG, "Raw keys: front=%d side=%d", front, side);
}
#endif

void app_main(void)
{
    // Start with the selected board's first power GPIO, before any bus traffic.
    ESP_ERROR_CHECK(esp_board_manager_init());
    esp_board_info_t info = {0};
    ESP_ERROR_CHECK(esp_board_manager_get_board_info(&info));
    void *raw = NULL;
    ESP_ERROR_CHECK(esp_board_manager_get_device_config("epd", &raw));
    const dev_custom_epd_config_t *epd = raw;
    idle_high(epd->cs_gpio_num);
#if CONFIG_IDF_TARGET_ESP32C3
    ESP_ERROR_CHECK(esp_board_manager_get_device_config("fs_sdcard", &raw));
    const dev_fs_fat_config_t *card = raw;
    idle_high(card->sub_cfg.spi.cs_gpio_num);
    sample_keys();
#endif
    ESP_ERROR_CHECK(esp_board_manager_get_periph_handle(epd->peripheral_name, &raw));
    const periph_spi_handle_t *spi = raw;
    ESP_LOGI(TAG, "%s (%s): %dx%d, SPI host %d, %" PRId32 " Hz",
             info.name, info.chip, epd->width, epd->height, (int)spi->spi_port, epd->clock_hz);
    ESP_LOGI(TAG, "CS=%d DC=%d RST=%d BUSY=%d", epd->cs_gpio_num, epd->dc_gpio_num,
             epd->rst_gpio_num, epd->busy_gpio_num);
    const size_t count = sizeof(epd->controller_candidates) / sizeof(epd->controller_candidates[0]);
    for (size_t i = 0; i < count; ++i) {
        ESP_LOGI(TAG, "Candidate (not probed): %s", epd->controller_candidates[i]);
    }
    // No card mount, panel reset, refresh or controller identification.
}
