/*
 * Battery state estimation for one CR123A (Li-MnO2, IEC CR17345) behind one
 * TPS63900 (pure C).
 *
 * What is measured: the cell's terminal voltage (VBAT) through a switched
 * divider while the chip is awake for the measurement. The cell carries that
 * load through the converter, so it reads below its rest voltage by the load
 * current times its internal resistance, which grows with age and with cold.
 * The estimate below is therefore an indication, not a fuel gauge, and its
 * thresholds are bring-up tunables (Kconfig).
 *
 * The CR123A carries the radio bursts down to nearly empty (power model,
 * hardware/analysis/results/cr123a_summary.md), but its voltage is very flat:
 * about 2.92 V from a few percent used to more than half used (Panasonic,
 * 20 mA, 20 degC). The table therefore reads 100 % on the whole plateau and
 * counts down only below the 2900 mV knee (battery_model.c, firmware 0.6.0);
 * battery_pct.h keeps the published value from jumping.
 *
 * The logic keeps per-position arrays (BAT_CELL_COUNT; an early design had two cells).
 * With one cell the pack is that cell.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define BAT_CELL_COUNT 1

/* Values match Matter PowerSource BatChargeLevelEnum. */
typedef enum {
    BAT_LEVEL_OK = 0,
    BAT_LEVEL_WARNING = 1,
    BAT_LEVEL_CRITICAL = 2,
} bat_level_t;

typedef struct {
    uint16_t present_mv;       /* a cell is present above this voltage */
    uint8_t warn_enter_half;   /* pack charge (half-percent) below which -> WARNING */
    uint8_t warn_exit_half;    /* back to OK at/above this (and every cell present) */
    uint8_t crit_enter_half;   /* pack charge below which -> CRITICAL */
    uint8_t crit_exit_half;    /* CRITICAL -> WARNING at/above this */
    uint16_t crit_cell_mv;     /* best cell below this -> CRITICAL regardless of charge */
    uint16_t crit_cell_exit_mv;
} bat_policy_t;

/* warn/crit in percent; exit thresholds add 5 % / 50 mV of hysteresis. The
 * absolute Critical voltage, 2.5 V, is about 5 % left on the 20 mA curve
 * (14 % on the rescaled 0.6.0 table). */
#define BAT_POLICY_INIT(present, warn_pct, crit_pct)                                         \
    { .present_mv = (present), .warn_enter_half = (uint8_t)((warn_pct) * 2),               \
      .warn_exit_half = (uint8_t)((warn_pct) * 2 + 10), .crit_enter_half = (uint8_t)((crit_pct) * 2), \
      .crit_exit_half = (uint8_t)((crit_pct) * 2 + 10), .crit_cell_mv = 2500, .crit_cell_exit_mv = 2550 }

typedef struct {
    uint16_t cell_mv[BAT_CELL_COUNT];
    bool present[BAT_CELL_COUNT];
    uint8_t cell_half_pct[BAT_CELL_COUNT];
    uint8_t cells_present;
    uint16_t best_mv;          /* highest present cell, 0 if none */
    uint8_t pack_half_pct;     /* mean over all positions, an empty position counts 0 */
} bat_pack_t;

typedef struct {
    bool initialized;
    bat_level_t level;
} bat_state_t;

/* Piece-wise CR123A voltage table, result in Matter half-percent units (0..200). */
uint8_t bat_half_percent(uint32_t cell_mv);

/* Per-cell presence and percentage, pack aggregate. */
void bat_pack_from_cells(bat_pack_t *out, const uint32_t cell_mv[BAT_CELL_COUNT], const bat_policy_t *pol);

/* Charge level of the pack with hysteresis; the first call classifies directly.
 * No cell present is CRITICAL; with BAT_CELL_COUNT > 1 a missing cell is at least
 * WARNING. With one cell and no other supply, "no cell" while running means the
 * reading is wrong (divider, switch or ADC fault), which CRITICAL also flags. */
bat_level_t bat_pack_update(bat_state_t *st, const bat_policy_t *pol, const bat_pack_t *pack);

#ifdef __cplusplus
}
#endif
