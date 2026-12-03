# Firmware changelog

The version lives in `firmware/CMakeLists.txt` (`PROJECT_VER`, `PROJECT_VER_NUMBER`) and nowhere else.
It is shown as "Firmware" in Apple Home (Matter SoftwareVersionString), by the console command `status`,
and in the names of the delivered files (`th_sensor_<board>_<profile>_v<version>_merged.bin`).
Bump it for every build handed out, and add a section here.

## 0.6.9 (2026-12-03)

- Same code as 0.6.8, only the version differs: the `.ota` image of this version is the first over-the-air
  update to test on a device running 0.6.8.

## 0.6.8 (2026-12-03)

- Matter OTA Requestor enabled (`CONFIG_ENABLE_OTA_REQUESTOR=y`): esp_matter adds the OTA Software Update
  Requestor cluster to endpoint 0; new images go to the other ota_N slot. This version must be flashed
  by cable once. Needs an OTA provider (Home Assistant Matter Server, chip-tool `ota-provider-app`);
  Apple Home does not update devices with a test VID.
- `tools/make_ota.sh <build dir> <out.ota>`: Matter OTA image with connectedhomeip `ota_image_tool.py`
  (VID/PID from the build's sdkconfig, version string/number from `firmware/CMakeLists.txt`).
- Not yet tested with an OTA provider.

## 0.6.7 (2026-12-03)

- LED: slow blink (150 ms every 2 s) for as long as a commissioning window is open, including the
  window opened at boot on an uncommissioned device; off when commissioning completes (then the 2 long
  "commissioned" blinks) or the window closes. Was 3 fast blinks when the window opened. Other patterns
  (button acknowledge, identify) interrupt it and it resumes. The chip may light-sleep between blinks.
- Clocks as 0.6.6 (32.768 kHz crystal). ICD slow poll stays 15 s: Apple Home "Turn On Pairing Mode"
  times out (decisions D35); a triple press on the button opens the window instead.

## 0.6.6 (2026-12-02)

- Clocks back to the 0.1.0-0.6.0 configuration: RTC slow clock from the 32.768 kHz crystal Y1, BLE
  low-power clock = system RTC slow clock, at the user's request (the crystal was not the cause of the
  start-up resets fixed in 0.6.5). Commissioning worked with 0.6.1-0.6.4 (user report), so the clock is
  not why commissioning failed once with 0.6.5; that attempt also ran into the commissioning window
  closing (decisions D34).
- 0.6.5 TX-power fix and 0.6.4 radio start delay kept.
- Triple press while the commissioning window is open restarts its full 180 s (it did nothing; in the
  failed 0.6.5 attempt the boot-time window closed while the phone was connected). Not while a
  commissioner holds the fail-safe.
- `APP_EARLY_TX_POWER` (default on) makes the 0.6.5 early TX power optional; overlay
  `sdkconfig.defaults.nowrap` turns it off to check whether it is what broke commissioning on 0.6.5.

## 0.6.5 (2026-12-02)

- **Root cause of "commissioned device does not start on the cell"**: the 802.15.4 driver initialises
  its power table to the chip maximum (+20 dBm on ESP32-H2, `ieee802154_pib_init()`), the ESP
  OpenThread radio port ignores the per-frame power, and the configured 5 dBm was only applied at
  `kServerReady`. A commissioned device starts attaching as soon as OpenThread runs, so its first MLE
  frames went out at +20 dBm; on the CR123A (2.98 V) the rail collapsed and the TPS3839 reset the chip
  about 50 ms after `OT_STATE: netif up`, in a loop (UART log from the first board). Booted on 3.3 V it
  survived those frames and then ran at 5 dBm. Fix: `-Wl,--wrap=esp_ieee802154_enable` sets the
  configured power right after the driver is enabled, before OpenThread can transmit. Verified in the
  ELF: `esp_openthread_radio_init` calls `__wrap_esp_ieee802154_enable`. Not yet run on the board.
- The 0.6.4 radio start delay stays (3 s, longer after early resets).

## 0.6.4 (2026-12-02)

- Radio start delay: Matter/Thread start `APP_RADIO_START_DELAY_MS` (3 s) after boot. On the first
  board a commissioned device started on the CR123A reset in a loop (Thread attach about one second
  after power-up), while the same board booted on a 3.3 V supply and then moved to the cell kept
  running. Each early reset since the last stable run (power guard count) triples the wait, up to
  60 s, and the LED shows the error pattern (2 long blinks) at that boot. The button works during the
  wait; the chip light-sleeps.
- Host tests: 49 tests, 314 checks.

## 0.6.3 (2026-12-02)

- Diagnostic overlay `sdkconfig.defaults.uartlog` (on top of `battery`): console and all logs (ROM,
  bootloader, application, Matter, OpenThread NOTE) on UART0, 115200 8N1, readable with a USB-TTL
  adapter on J1 pin 1 + GND. Power guard and light sleep as in the field build.
- `APP_BOOT_BLINK` (default off, on in `uartlog`): one LED blink at every boot, so a reset loop is
  visible without tools.
- Each battery reading is logged at INFO (VBAT, estimate, published %, level).
- Diagnostic overlay `sdkconfig.defaults.nosleep` (after `uartlog`): no automatic light sleep, to tell a
  light-sleep fault from anything else (the failure seen on the first board only appears once the device
  is commissioned, i.e. once it runs Thread as a sleepy end device).
- Battery and debug builds behave as 0.6.2.

## 0.6.2 (2026-12-02)

- Console command `xtal32k` for bring-up of the 32.768 kHz crystal Y1 (docs/test_plan.md T-09): starts
  Y1 if it is off, reports the start-up time, then 5 readings of its frequency and ppm measured by the
  chip against the module's 32 MHz crystal (`rtc_clk_cal`, about 1 s each), and says whether C27/C28
  should go up or down. `xtal32k out <0-4>` routes the buffered 32 kHz clock to an unused GPIO
  (`esp_clock_output_start`), `xtal32k out off` stops it. Y1 is switched off again afterwards unless it
  is the RTC slow clock. Run with USB connected. The RTC slow clock stays on the internal RC.

## 0.6.1 (2026-12-02)

- USER button: ext1 wake-up re-armed after every press. With the peripheral power domain off in light
  sleep, IDF only supports ext1 (LP IO) wake-up; espressif/button 4.2.1 disarms ext1 in
  `exit_power_save()` and never re-arms it. On the real board the button still worked on 0.5.x with
  the same code, so this is a safety net, not the cause of the 0.6.0 failure (the whole chip stopped).
- RTC slow clock from the internal RC instead of the 32.768 kHz crystal, BLE LP clock from the main
  crystal, as in the esp-matter icd_app example. ESP32-H2 has no XTAL32K watchdog, so a crystal that
  stops in light sleep would leave the chip asleep for ever (suspected cause of "connected, then dead",
  not proven). Y1 is no longer used.

## 0.6.0 (2026-12-02)

- Battery percentage: the whole voltage plateau of the CR123A (>= 2900 mV) now reads 100 %. Below that
  knee the rest of the Panasonic 20 mA curve is rescaled to 100 .. 0 % (2870 mV 81 %, 2820 64 %,
  2750 47 %, 2650 28 %, 2500 14 %, 2250 3 %, 2000 0 %). On 0.5.x a fresh cell fell from 100 % to 90 %
  in one night because 10 mV moved the value by a whole 10 % step on the plateau.
- The stored estimate carries a table version (NVS `bat_pct/tbl` = 2); an estimate made with the old
  table is dropped at boot, otherwise it could never rise to the new value.
- Warning (< 20 %) now corresponds to about 2560 mV; Critical stays < 8 % or < 2500 mV.
- Host tests: 48 tests, 307 checks.

## 0.5.1 (2026-12-02)

- Power guard: the reset-loop rule is off by default (`APP_GUARD_RESET_LOOP=n`). Re-seating the cell,
  however often, no longer puts the device to deep sleep. On the first board, even with all four
  100 µF capacitors fitted, re-seating the CR123A still ended in 3 slow blinks and deep sleep: the
  guard cannot tell a re-seated cell from a brown-out reset, and the power model finds no brown-out
  with this cell. The guard now sleeps only when the cell reads below 2.2 V at boot
  (`APP_BOOT_MIN_CELL_MV`); 3 slow blinks therefore mean "battery too low". Early resets are still
  counted and shown by `status`. `APP_GUARD_RESET_LOOP=y` restores the 0.3.0–0.5.0 rule.
- Host tests: 48 tests, 303 checks.

## 0.5.0 (2026-11-30)

The repository keeps only the CR123A board (TH-SENSOR-H2W-123); the firmware no longer supports the
CR2450 boards.

- `APP_CELL_CR123A` / `sdkconfig.defaults.cr123a` removed: the CR123A table, Power Source texts and
  thresholds are the defaults. Build with `sdkconfig.defaults;sdkconfig.defaults.battery` (or `debug`).
- The coin-cell voltage table and `BAT_POLICY_INIT_CR123A` are gone; `bat_half_percent()` and
  `bat_pack_from_cells()` take the CR123A table.
- `board_pins.h` names WROOM-02C module pins (it used MINI-1 pad numbers); `tools/check_pinmap.py`
  checks the WROOM-02C board only.

Behaviour on the H2W-123 board is the same as 0.4.0 built with the `cr123a` overlay.

## 0.4.0 (2026-11-30)

Fixes from the firmware review (`docs/reports/firmware_review.md`), branch `review/fixes`:

- M1: the task watchdog restarts a hung device (`CONFIG_ESP_TASK_WDT_PANIC`, 10 s) instead of only
  logging; the power guard bounds any restart loop.
- M2: field log levels (WARN, OpenThread CRIT, bootloader WARN) live in `sdkconfig.defaults`, so a
  plain `idf.py build` is no longer a verbose build; the debug profile raises them.
- L1: a shorter `meas_interval` / `bat_interval` set from the console applies at once.
- L2: the controller's longest wait is clamped to 1 h (`pdMS_TO_TICKS()` wraps above ~71 min).
- L5: two comments named the wrong resistors.

Battery and debug profiles otherwise behave as in 0.3.0.

## 0.3.0 (2026-11-30)

- CR123A profile: the power guard allows 5 early resets (was 2) and a boot counts as stable after
  120 s (was 600 s). Re-seating the cell or re-plugging the programmer during assembly no longer
  sends the board to deep sleep (LED 3 slow blinks). The low-battery rule (no radio below
  2.2 V at boot) is unchanged. CR2450 boards keep 2 / 600 s.

## 0.2.0 (2026-11-30)

First numbered build. Same code as commit `afa92e5`, plus:

- Version numbering: `PROJECT_VER` 0.2.0 / `PROJECT_VER_NUMBER` 200; `status` prints the firmware version.

Contents since the hardware commit `8d6251a` (builds handed out before 0.2.0 all reported 0.1.0):

- `afa92e5` Temperature and humidity are written to the Matter cluster objects; before, controllers
  read null (Apple Home showed 0). The next sample after the server starts or a fabric is added is
  always published.
- `62bcc52` Battery percentage only falls, needs two (cold: four) lower readings, 10 % steps,
  persisted in NVS; new cell detected from the voltage.
- `4510894` Basic Information: VendorName "Haxeko", ProductName "Matter Temperature Sensor",
  SerialNumber = base MAC.

## 0.1.0

Rev B firmware as built in `docs/reports/firmware_build.md`.
