// Host doubles for BMGR, GPIO, FreeRTOS and the I2C master driver.
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef int esp_err_t;
typedef int gpio_num_t;
typedef uint32_t TickType_t;
typedef struct { int gpio_num; } periph_gpio_handle_t;
typedef void *i2c_master_dev_handle_t;
typedef struct { int dev_addr_length, device_address, scl_speed_hz; } i2c_device_config_t;
typedef struct {
    int peripheral_count;
    const char *peripheral_name;
    int off_ms, settle_ms;
} dev_custom_sd_power_config_t;
enum { ESP_OK, ESP_ERR_INVALID_ARG, REF, HOLD, LOW, HIGH, ADD, READ, WRITE, REMOVE, RELEASE };
#define I2C_ADDR_BIT_LEN_7 7
#define CUSTOM_DEVICE_IMPLEMENT(id, start, stop) \
    static int (*id##_init)(void *, int, void **) = start; \
    static int (*id##_deinit)(void *) = stop

static int failure, refs, level, removed, writes, waits;
static TickType_t ticks;
static periph_gpio_handle_t gpio = {5};

static void vTaskDelay(TickType_t t)
{
    ticks = t;
    waits++;
}

static int esp_board_periph_ref_handle(const char *name, void **out)
{
    if (failure == REF) return REF;
    refs++;
    *out = &gpio;
    return ESP_OK;
}

static int esp_board_periph_unref_handle(const char *name)
{
    assert(refs == 1);
    refs--;
    return failure == RELEASE ? RELEASE : ESP_OK;
}

static int gpio_set_level(int pin, int value)
{
    assert(pin == 5 && refs == 1);
    int op = value ? HIGH : LOW;
    if (failure == op) return op;
    level = value;
    return ESP_OK;
}

static int gpio_hold_dis(int pin)
{
    assert(level == 1);
    return failure == HOLD ? HOLD : ESP_OK;
}

static int i2c_master_bus_add_device(void *bus, const i2c_device_config_t *cfg, void **dev)
{
    assert(refs == 1 && cfg->device_address == 0x20);
    *dev = bus;
    return failure == ADD ? ADD : ESP_OK;
}

static int i2c_master_bus_rm_device(void *dev)
{
    removed++;
    return failure == REMOVE ? REMOVE : ESP_OK;
}

static int i2c_master_transmit_receive(void *dev, uint8_t *reg, int tx, uint8_t *data, int rx, int timeout)
{
    assert(*reg == 2 && tx == 1 && rx == 2);
    data[0] = 0xf0;
    data[1] = 0x80;
    return failure == READ ? READ : ESP_OK;
}

static int i2c_master_transmit(void *dev, uint8_t *data, int len, int timeout)
{
    assert(len == 3 && data[0] == 2 && data[1] == 0xf0 && data[2] == 0x81);
    writes++;
    return failure == WRITE ? WRITE : ESP_OK;
}

#include "gpio_power.h"
#include "i2c_control.h"

INK_ACTIVE_LOW_POWER(sd_power);

static int update(void *dev, const void *cfg, bool enable)
{
    return ink_update(dev, 2, 2, 0x100, enable ? 0x100 : 0);
}

int main(void)
{
    ink_wait_ms(0);
    assert(waits == 0);
    for (int ms = 1; ms <= 120; ++ms) {
        ink_wait_ms(ms);
        assert((ticks - 1) * 1000 >= ms * configTICK_RATE_HZ);
        assert((ticks - 2) * 1000 < ms * configTICK_RATE_HZ);
    }

    dev_custom_sd_power_config_t cfg = {1, "gate", 80, 120};
    void *out = NULL;
    assert(sd_power_init(&cfg, 0, &out) == ESP_ERR_INVALID_ARG);
    for (failure = REF; failure <= HIGH; ++failure) {
        assert(sd_power_init(&cfg, sizeof(cfg), &out) == failure);
        assert(!refs && !out);
        if (failure == LOW || failure == HOLD) assert(level == 1);
    }
    failure = 0;
    waits = 0;
    assert(sd_power_init(&cfg, sizeof(cfg), &out) == ESP_OK);
    assert(waits == 2 && level == 0 && refs == 1);
    failure = HIGH;
    assert(sd_power_deinit(out) == HIGH && refs == 1); // BMGR retries failed deinit.
    failure = 0;
    assert(sd_power_deinit(out) == ESP_OK && refs == 0 && level == 1);

    assert(ink_update(&gpio, 2, 3, 0, 0) == ESP_ERR_INVALID_ARG);
    assert(ink_control("bus", 0x20, 400000, update, &cfg, false) == ESP_OK && writes == 0);
    for (failure = ADD; failure <= RELEASE; ++failure) {
        removed = 0;
        assert(ink_control("bus", 0x20, 400000, update, &cfg, true) == failure);
        assert(removed == (failure != ADD) && refs == 0);
    }
    return 0;
}
