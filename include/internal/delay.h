#pragma once

#include <stdint.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static inline void ink_wait_ms(uint32_t ms)
{
    if (ms) {
        // Round up to whole ticks, then allow for the partial first tick.
        uint64_t ticks = ((uint64_t)ms * configTICK_RATE_HZ + 999) / 1000;
        vTaskDelay((TickType_t)(ticks + 1));
    }
}
