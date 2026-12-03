/*
 * Board pin map — single source of truth for firmware.
 *
 * Board: TH-SENSOR-H2W-123 Rev C (hardware/wroom123/kicad/th_sensor_h2w123.kicad_sch); Rev A/B use the
 * same GPIOs, except that their J1 also carries USB D-/D+.
 * Module: ESP32-H2-WROOM-02C-H4S (datasheet v1.2, Table 2 "Pin Definitions").
 *
 * Every assignment below must match docs/pinmap.md and the net names in the
 * KiCad schematic. tools/check_pinmap.py cross-checks this file against the
 * exported KiCad netlist; run it after any change on either side.
 *
 * Module pin numbers are given for traceability (WROOM-02C pin, not chip pin).
 */
#pragma once

/* ---- Strapping / boot ---------------------------------------------------
 * GPIO9: BOOT strap, weak pull-up inside, external 10k pull-up on the board.
 *        Low at reset (with GPIO8 high) = Joint Download Boot.
 *        Re-used as the single USER button after boot (active low).
 * GPIO8: strap, floating inside; external 10k pull-up so that GPIO9 low at
 *        reset selects download mode. Not used by the application.
 * GPIO25: JTAG-source strap only when EFUSE_STRAP_JTAG_SEL_ENABLE=1 (not
 *        burnt by default). Left unconnected.
 */
#define BOARD_GPIO_USER_BUTTON      9   /* module pin 8, net BTN_USER, active low */
#define BOARD_USER_BUTTON_ACTIVE    0
#define BOARD_GPIO_STRAP8           8   /* module pin 7, net STRAP_GPIO8 (10k to 3V3) */

/* ---- SHT40 on I2C (external 10k pull-ups to 3V3) ------------------------ */
#define BOARD_GPIO_I2C_SDA          10  /* module pin 5, net I2C_SDA */
#define BOARD_GPIO_I2C_SCL          11  /* module pin 6, net I2C_SCL */
#define BOARD_I2C_PORT              0
#define BOARD_I2C_FREQ_HZ           100000

/* ---- Status LED (active high, 0603 red LED + 1k to GND) ----------------- */
#define BOARD_GPIO_LED              22  /* module pin 15, net LED */
#define BOARD_LED_ACTIVE            1

/* ---- Cell voltage sense (switched 470k/470k divider) ---------------------
 * Power path (docs/architecture.md): one CR123A, wired to the board, feeds
 * one TPS63900; VBAT is after the fuse F1 and before the 0R measurement link.
 * GPIO12 drives the gate of the low-side NMOS switch (Q3) that connects the
 * divider bottom to GND (1M gate pull-down keeps it off in reset/sleep).
 * The divider mid-point has 22 nF to GND: tau = 235 kOhm * 22 nF = 5.2 ms.
 */
#define BOARD_GPIO_VBAT_MEAS_EN     12  /* module pin 10, net VBAT_MEAS_EN */
#define BOARD_GPIO_VBAT_SENSE       5   /* module pin 4, net VBAT_SENSE, ADC1_CH4 */
#define BOARD_VBAT_ADC_UNIT         0   /* ADC_UNIT_1 */
#define BOARD_VBAT_ADC_CHANNEL      4   /* ADC_CHANNEL_4 */
#define BOARD_VBAT_DIVIDER_NUM      2   /* V_cell = V_sense * NUM / DEN */
#define BOARD_VBAT_DIVIDER_DEN      1
#define BOARD_VBAT_SETTLE_MS        30  /* > 5 tau */

/* ---- 32.768 kHz crystal (RTC slow clock) -------------------------------- */
#define BOARD_GPIO_XTAL32K_P        13  /* module pin 11, net XTAL_32K_P */
#define BOARD_GPIO_XTAL32K_N        14  /* module pin 12, net XTAL_32K_N */

/* ---- Debug interfaces (J1, bare pads on the back, not fitted) -----------
 * Rev C: one row BOOT 3V3 GND RX TX; the USB pins are not connected on the
 * board (Rev A/B: 2x3 pads with D+/D-). The USB-Serial/JTAG peripheral keeps
 * its pins, so a build with the USB console still runs; it just has no cable.
 */
#define BOARD_GPIO_UART0_RX         23  /* module pin 21, net U0RXD (RXD0) */
#define BOARD_GPIO_UART0_TX         24  /* module pin 22, net U0TXD (TXD0) */
#define BOARD_GPIO_USB_DM           26  /* module pin 23, USB D-: to J1 on Rev A/B, open on Rev C */
#define BOARD_GPIO_USB_DP           27  /* module pin 24, USB D+: to J1 on Rev A/B, open on Rev C */

/* ---- Pins with no connection on the board ---------------------------------
 * Configured by board_init() as input-disabled with pull-down so that they
 * cannot float (ESP32-H2 HW design guidelines, section "GPIO").
 * GPIO25 has no internal pulls; input is disabled instead.
 */
#define BOARD_UNUSED_GPIO_LIST      { 0, 1, 2, 3, 4, 25 }
