/*
 * Reported battery percentage (pure C), on top of the voltage table of
 * battery_model.c. The same rules as most commercial battery sensors:
 *
 *  - The estimate only goes down. It goes up only on the very first reading,
 *    or when a new cell is detected: the reading is >= new_cell_mv and at
 *    least new_cell_rise_mv above the voltage stored with the estimate.
 *  - A lower value needs confirmation: it is applied once warm_confirm
 *    consecutive readings are all below the estimate, and then only down to
 *    the highest of them (one reading inside a radio burst cannot pull it
 *    down). If any reading of that run was taken below cold_milli_c the run
 *    needs cold_confirm readings instead, because a cold cell reads low; a
 *    device that is always cold still updates, from its best cold reading.
 *  - What is published is the estimate rounded UP to step_pct (100, 90, ...
 *    with 10 %), and 0 only when the estimate is 0. BatChargeLevel uses the
 *    unrounded estimate.
 *
 * The caller persists {half, mv} whenever bat_pct_update() reports a change
 * (a few hundred writes over a cell's life at most), so that a reset cannot
 * raise the value, and restores it with bat_pct_restore() at boot.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    uint16_t new_cell_mv;       /* new cell: reading at least this ...          */
    uint16_t new_cell_rise_mv;  /* ... and this much above the stored voltage  */
    int32_t cold_milli_c;       /* readings below this temperature are "cold"  */
    uint8_t warm_confirm;       /* readings needed to lower the estimate       */
    uint8_t cold_confirm;       /* the same when one of them was cold          */
    uint8_t step_pct;           /* published step in percent (1 = no rounding) */
} bat_pct_policy_t;

typedef struct {
    bool have;                  /* an estimate exists (first reading or restored) */
    uint8_t half;               /* estimate, Matter half-percent 0..200           */
    uint16_t mv;                /* cell voltage of the reading that set it        */
    uint8_t run_count;          /* consecutive readings below the estimate        */
    uint8_t run_best;           /* highest of them (half-percent)                 */
    bool run_cold;              /* one of them was cold                           */
} bat_pct_state_t;

typedef enum {
    BAT_PCT_SAME = 0,           /* estimate unchanged                    */
    BAT_PCT_FIRST,              /* first estimate (nothing restored)     */
    BAT_PCT_NEW_CELL,           /* new cell detected: estimate reset     */
    BAT_PCT_LOWERED,            /* confirmed lower estimate              */
} bat_pct_change_t;

/* Empty state (no estimate). */
void bat_pct_init(bat_pct_state_t *st);

/* Estimate saved before the last reset. */
void bat_pct_restore(bat_pct_state_t *st, uint8_t half, uint16_t mv);

/* One battery reading: its table value (half-percent), its cell voltage and,
 * if known, the temperature at that time. Anything but BAT_PCT_SAME means
 * st->half / st->mv changed and should be persisted. */
bat_pct_change_t bat_pct_update(bat_pct_state_t *st, const bat_pct_policy_t *pol, uint8_t fresh_half,
                                uint16_t mv, bool temp_valid, int32_t temp_milli_c);

/* Published value: the estimate rounded up to the policy step. */
uint8_t bat_pct_report_half(const bat_pct_policy_t *pol, uint8_t half);

#ifdef __cplusplus
}
#endif
