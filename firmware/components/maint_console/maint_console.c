/*
 * Maintenance console commands.
 */
#include "maint_console.h"

#include <inttypes.h>
#include <stdlib.h>
#include <string.h>
#include "board_pins.h"
#include "esp_clock_output.h"
#include "esp_console.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "sdkconfig.h"
#include "soc/rtc.h"

static const char *TAG = "console";
static maint_console_ops_t s_ops;

static bool parse_i32(const char *s, int32_t *out)
{
    char *end = NULL;
    long v = strtol(s, &end, 10);
    if (!s[0] || *end != '\0') {
        return false;
    }
    *out = (int32_t)v;
    return true;
}

static int cmd_status(int argc, char **argv)
{
    s_ops.print_status();
    return 0;
}

static int cmd_measure(int argc, char **argv)
{
    s_ops.request_measure();
    printf("measurement requested\n");
    return 0;
}

static int cmd_battery(int argc, char **argv)
{
    s_ops.request_battery();
    printf("battery measurement requested\n");
    return 0;
}

static int cmd_config(int argc, char **argv)
{
    if (argc == 1 || (argc == 2 && strcmp(argv[1], "show") == 0)) {
        s_ops.print_config();
        return 0;
    }
    int32_t v;
    if (argc == 4 && strcmp(argv[1], "set") == 0 && parse_i32(argv[3], &v)) {
        esp_err_t err = s_ops.config_set(argv[2], v);
        if (err == ESP_OK) {
            printf("ok\n");
            return 0;
        }
        printf("rejected: %s\n", esp_err_to_name(err));
        return 1;
    }
    printf("usage: config [show]\n"
           "       config set <key> <value>\n"
           "keys:  temp_offset (0.01 degC, -500..500), rh_offset (0.01 %%RH, -1000..1000),\n"
           "       meas_interval (s, 10..3600), bat_interval (s, 600..86400),\n"
           "       temp_deadband (0.01 degC, 0..200), rh_deadband (0.01 %%RH, 0..1000),\n"
           "       led (0/1), tx_power (dBm, -24..8)\n");
    return 1;
}

static int cmd_heater(int argc, char **argv)
{
    int32_t mw = 0, ms = 0;
    if (argc != 3 || !parse_i32(argv[1], &mw) || !parse_i32(argv[2], &ms)) {
        printf("usage: heater <20|110> <100|1000>\n"
               "Runs one SHT40 heater pulse (maintenance, e.g. after condensation).\n"
               "The heated reading is printed but never published; scheduled\n"
               "publishing is suspended until the sensor has cooled down.\n");
        return 1;
    }
    esp_err_t err = s_ops.heater(mw, ms);
    if (err != ESP_OK) {
        printf("heater: %s\n", esp_err_to_name(err));
        return 1;
    }
    return 0;
}

static int cmd_window(int argc, char **argv)
{
    s_ops.open_window();
    printf("commissioning window requested\n");
    return 0;
}

static int cmd_factory_reset(int argc, char **argv)
{
    if (argc != 2 || strcmp(argv[1], "confirm") != 0) {
        printf("usage: factory_reset confirm\n"
               "Erases fabrics, Thread dataset, Matter KVS and app settings.\n"
               "Factory provisioning data (fctry / esp_secure_cert) is kept.\n");
        return 1;
    }
    s_ops.factory_reset();
    return 0;
}

/* ---- xtal32k: bring-up of the 32.768 kHz crystal Y1 (docs/test_plan.md T-09) ----
 *
 * The chip measures Y1 itself: rtc_clk_cal() counts main-crystal cycles (32 MHz,
 * inside the module, about +-10 ppm) over N cycles of the 32 kHz crystal and
 * returns the period in microseconds, Q13.19. Nothing touches the crystal pins,
 * so the measurement does not load the oscillator the way a scope probe does.
 * Run it with USB connected (the chip then stays out of light sleep). */
#define XT_SETTLE_MS 500
#define XT_START_TIMEOUT_MS 5000
#define XT_MEAS_CYCLES 32768u        /* about 1 s per reading */
#define XT_MEAS_COUNT 5

static esp_clock_output_mapping_handle_t s_clkout;
static int s_clkout_gpio = -1;
static bool s_xt_enabled_by_us;

static bool xt_is_rtc_source(void)
{
    return rtc_clk_slow_src_get() == SOC_RTC_SLOW_CLK_SRC_XTAL32K;
}

static double xt_freq_from_cal(uint32_t cal)
{
    return 1e6 * (double)(1u << RTC_CLK_CAL_FRACT) / (double)cal;
}

/* Enable Y1 if needed; returns the start-up time in ms, or -1 if it never ran. */
static int xt_start(void)
{
    const bool was_on = rtc_clk_32k_enabled();
    if (!was_on) {
        rtc_clk_32k_enable(true);
        s_xt_enabled_by_us = true;
    }
    const int64_t t0 = esp_timer_get_time();
    for (;;) {
        /* 100 cycles = 3 ms: returns 0 while the oscillator has not started */
        if (rtc_clk_cal(RTC_CAL_32K_XTAL, 100) != 0) {
            return was_on ? 0 : (int)((esp_timer_get_time() - t0) / 1000);
        }
        if (esp_timer_get_time() - t0 > (int64_t)XT_START_TIMEOUT_MS * 1000) {
            return -1;
        }
        vTaskDelay(pdMS_TO_TICKS(20));
    }
}

static void xt_stop_if_ours(void)
{
    if (s_xt_enabled_by_us && s_clkout_gpio < 0 && !xt_is_rtc_source()) {
        rtc_clk_32k_enable(false);
        s_xt_enabled_by_us = false;
    }
}

static bool xt_gpio_allowed(int gpio)
{
    static const int unused[] = BOARD_UNUSED_GPIO_LIST;
    for (size_t i = 0; i < sizeof(unused) / sizeof(unused[0]); i++) {
        if (unused[i] == gpio && gpio != 25) {     /* GPIO25 is a strap pin */
            return true;
        }
    }
    return false;
}

static int cmd_xtal32k(int argc, char **argv)
{
    if (argc >= 2 && strcmp(argv[1], "out") == 0) {
        if (argc >= 3 && strcmp(argv[2], "off") == 0) {
            if (s_clkout_gpio >= 0) {
                esp_clock_output_stop(s_clkout);
                printf("clock output on GPIO%d stopped\n", s_clkout_gpio);
                s_clkout_gpio = -1;
            }
            xt_stop_if_ours();
            return 0;
        }
        int32_t gpio = -1;
        if (argc < 3 || !parse_i32(argv[2], &gpio) || !xt_gpio_allowed((int)gpio)) {
            printf("usage: xtal32k out <0|1|2|3|4> | xtal32k out off  (unused GPIOs, module pins 28/27/26/25/3)\n");
            return 1;
        }
        if (s_clkout_gpio >= 0) {
            printf("already on GPIO%d; run 'xtal32k out off' first\n", s_clkout_gpio);
            return 1;
        }
        int ms = xt_start();
        if (ms < 0) {
            printf("32 kHz crystal did not start within %d ms\n", XT_START_TIMEOUT_MS);
            xt_stop_if_ours();
            return 1;
        }
        esp_err_t err = esp_clock_output_start(CLKOUT_SIG_XTAL32K, (gpio_num_t)gpio, &s_clkout);
        if (err != ESP_OK) {
            printf("clock output: %s\n", esp_err_to_name(err));
            xt_stop_if_ours();
            return 1;
        }
        s_clkout_gpio = (int)gpio;
        printf("XTAL32K buffered output on GPIO%d (measure there, not on the crystal pins)\n", s_clkout_gpio);
        return 0;
    }
    if (argc >= 2 && strcmp(argv[1], "measure") != 0) {
        printf("usage: xtal32k [measure] | xtal32k out <gpio> | xtal32k out off\n");
        return 1;
    }

    printf("RTC slow clock in use: %s\n", xt_is_rtc_source() ? "32 kHz crystal (Y1)" : "internal RC");
    const bool was_on = rtc_clk_32k_enabled();
    int ms = xt_start();
    if (ms < 0) {
        printf("FAIL: 32 kHz crystal did not oscillate within %d ms (check Y1, C27/C28, soldering)\n",
               XT_START_TIMEOUT_MS);
        xt_stop_if_ours();
        return 1;
    }
    if (was_on) {
        printf("crystal was already running\n");
    } else {
        printf("start-up: %d ms (first oscillation seen)\n", ms);
    }
    vTaskDelay(pdMS_TO_TICKS(XT_SETTLE_MS));

    double sum = 0, fmin = 1e9, fmax = 0;
    int ok = 0;
    for (int i = 0; i < XT_MEAS_COUNT; i++) {
        uint32_t cal = rtc_clk_cal(RTC_CAL_32K_XTAL, XT_MEAS_CYCLES);
        if (cal == 0) {
            printf("  #%d: no oscillation (stopped?)\n", i + 1);
        } else {
            double f = xt_freq_from_cal(cal);
            printf("  #%d: %.4f Hz  %+.1f ppm\n", i + 1, f, (f / 32768.0 - 1.0) * 1e6);
            sum += f;
            fmin = f < fmin ? f : fmin;
            fmax = f > fmax ? f : fmax;
            ok++;
        }
        vTaskDelay(pdMS_TO_TICKS(20));      /* let the idle task run (task watchdog) */
    }
    if (ok > 0) {
        double f = sum / ok;
        double ppm = (f / 32768.0 - 1.0) * 1e6;
        printf("mean %.4f Hz  %+.1f ppm  (spread %.1f ppm, %d/%d readings)\n", f, ppm,
               (fmax - fmin) / 32768.0 * 1e6, ok, XT_MEAS_COUNT);
        printf("%s\n", ppm > 20 ? "HIGH: increase C27/C28 (same value on both)"
                       : ppm < -20 ? "LOW: decrease C27/C28 (same value on both)"
                       : "within +-20 ppm");
    }
    if (ok < XT_MEAS_COUNT) {
        printf("WARNING: the crystal stopped during the test: oscillation margin too small\n");
    }
    xt_stop_if_ours();
    return ok == XT_MEAS_COUNT ? 0 : 1;
}

static int cmd_reboot(int argc, char **argv)
{
    esp_restart();
    return 0;
}

esp_err_t maint_console_start(const maint_console_ops_t *ops)
{
    if (!ops) {
        return ESP_ERR_INVALID_ARG;
    }
    s_ops = *ops;

    esp_console_repl_t *repl = NULL;
    esp_console_repl_config_t repl_cfg = ESP_CONSOLE_REPL_CONFIG_DEFAULT();
    repl_cfg.prompt = "th-sensor>";
    repl_cfg.max_cmdline_length = 128;
    repl_cfg.task_stack_size = 4096;

    esp_err_t err;
#if CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG
    esp_console_dev_usb_serial_jtag_config_t hw_cfg = ESP_CONSOLE_DEV_USB_SERIAL_JTAG_CONFIG_DEFAULT();
    err = esp_console_new_repl_usb_serial_jtag(&hw_cfg, &repl_cfg, &repl);
#elif CONFIG_ESP_CONSOLE_UART_DEFAULT || CONFIG_ESP_CONSOLE_UART_CUSTOM
    esp_console_dev_uart_config_t hw_cfg = ESP_CONSOLE_DEV_UART_CONFIG_DEFAULT();
    err = esp_console_new_repl_uart(&hw_cfg, &repl_cfg, &repl);
#else
    ESP_LOGW(TAG, "no console device configured");
    return ESP_ERR_NOT_SUPPORTED;
#endif
    if (err != ESP_OK) {
        return err;
    }

    const esp_console_cmd_t cmds[] = {
        {.command = "status", .help = "Show sensor, battery, Matter and power-guard status", .func = cmd_status},
        {.command = "measure", .help = "Take a measurement now", .func = cmd_measure},
        {.command = "battery", .help = "Measure the battery voltage now", .func = cmd_battery},
        {.command = "config", .help = "Show or change settings (config set <key> <value>)", .func = cmd_config},
        {.command = "heater", .help = "Maintenance SHT40 heater pulse: heater <mW> <ms>", .func = cmd_heater},
        {.command = "window", .help = "Open a commissioning window", .func = cmd_window},
        {.command = "factory_reset", .help = "factory_reset confirm", .func = cmd_factory_reset},
        {.command = "reboot", .help = "Restart the chip", .func = cmd_reboot},
        {.command = "xtal32k",
         .help = "32.768 kHz crystal bring-up: xtal32k [measure] (start-up time, Hz, ppm) | "
                 "xtal32k out <0-4> (buffered clock on an unused GPIO) | xtal32k out off",
         .func = cmd_xtal32k},
    };
    for (size_t i = 0; i < sizeof(cmds) / sizeof(cmds[0]); i++) {
        esp_console_cmd_register(&cmds[i]);
    }
    err = esp_console_start_repl(repl);
    if (err == ESP_OK) {
        ESP_LOGI(TAG, "maintenance console started (type 'help')");
    }
    return err;
}
