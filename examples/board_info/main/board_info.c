#include <inttypes.h>
#include <stddef.h>
#include "sdkconfig.h"
#include "esp_board_manager.h"
#include "esp_log.h"
#include "gen_board_device_custom.h"
#if CONFIG_ESP_BOARD_PERIPH_SPI_SUPPORT
#include "driver/gpio.h"
#include "periph_spi.h"
#endif
#if CONFIG_ESP_BOARD_DEV_FS_FAT_SUB_SPI_SUPPORT
#include "dev_fs_fat.h"
#endif
#if CONFIG_IDF_TARGET_ESP32C3
#include "periph_adc.h"
#endif

static const char *TAG = "ink_boards";

#if CONFIG_ESP_BOARD_PERIPH_SPI_SUPPORT
static void idle_high(gpio_num_t pin)
{
    ESP_ERROR_CHECK(gpio_set_level(pin, 1));
    ESP_ERROR_CHECK(gpio_set_direction(pin, GPIO_MODE_OUTPUT));
    ESP_ERROR_CHECK(gpio_hold_dis(pin));
}
#endif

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
    // Apply the selected board's power and bus configuration first.
    ESP_ERROR_CHECK(esp_board_manager_init());
    esp_board_info_t info = {0};
    ESP_ERROR_CHECK(esp_board_manager_get_board_info(&info));
    void *raw = NULL;
    ESP_ERROR_CHECK(esp_board_manager_get_device_config("epd", &raw));
    const dev_custom_epd_config_t *epd = raw;
    ESP_LOGI(TAG, "Panel bus=%s mirror_x=%d mirror_y=%d", epd->bus, epd->mirror_x, epd->mirror_y);
#if CONFIG_ESP_BOARD_DEV_FS_FAT_SUB_SPI_SUPPORT
    ESP_ERROR_CHECK(esp_board_manager_get_device_config("fs_sdcard", &raw));
    const dev_fs_fat_config_t *card = raw;
    idle_high(card->sub_cfg.spi.cs_gpio_num);
#endif
#if CONFIG_IDF_TARGET_ESP32C3
    sample_keys();
#endif
#if CONFIG_INK_BOARDS_EPD_PARALLEL_16BIT
    ESP_LOGI(TAG, "%s (%s): %dx%d, parallel EPD D0=%d D15=%d CL=%d",
             info.name, info.chip, epd->width, epd->height, epd->d0_gpio_num,
             epd->d15_gpio_num, epd->cl_gpio_num);
#elif CONFIG_INK_BOARDS_EPD_PARALLEL_8BIT
    ESP_LOGI(TAG, "%s (%s): %dx%d, parallel EPD D0=%d D7=%d CL=%d",
             info.name, info.chip, epd->width, epd->height, epd->d0_gpio_num,
             epd->d7_gpio_num, epd->cl_gpio_num);
#else
    idle_high(epd->cs_gpio_num);
    ESP_ERROR_CHECK(esp_board_manager_get_periph_handle(epd->peripheral_name, &raw));
    const periph_spi_handle_t *spi = raw;
    ESP_LOGI(TAG, "%s (%s): %dx%d, SPI host %d, %" PRId32 " Hz",
             info.name, info.chip, epd->width, epd->height, (int)spi->spi_port, epd->clock_hz);
    ESP_LOGI(TAG, "CS=%d DC=%d RST=%d BUSY=%d", epd->cs_gpio_num, epd->dc_gpio_num,
             epd->rst_gpio_num, epd->busy_gpio_num);
#endif
    const size_t count = sizeof(epd->controller_candidates) / sizeof(epd->controller_candidates[0]);
    for (size_t i = 0; i < count; ++i) {
        ESP_LOGI(TAG, "Candidate (not probed): %s", epd->controller_candidates[i]);
    }
    // No card mount, panel reset, refresh or controller identification.
}
