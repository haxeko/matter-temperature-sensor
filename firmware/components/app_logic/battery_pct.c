#include "battery_pct.h"

#include <stddef.h>

#define HALF_MAX 200u

static void run_reset(bat_pct_state_t *st)
{
    st->run_count = 0;
    st->run_best = 0;
    st->run_cold = false;
}

static void set_estimate(bat_pct_state_t *st, uint8_t half, uint16_t mv)
{
    st->have = true;
    st->half = half;
    st->mv = mv;
    run_reset(st);
}

void bat_pct_init(bat_pct_state_t *st)
{
    st->have = false;
    st->half = 0;
    st->mv = 0;
    run_reset(st);
}

void bat_pct_restore(bat_pct_state_t *st, uint8_t half, uint16_t mv)
{
    set_estimate(st, half > HALF_MAX ? HALF_MAX : half, mv);
}

bat_pct_change_t bat_pct_update(bat_pct_state_t *st, const bat_pct_policy_t *pol, uint8_t fresh_half,
                                uint16_t mv, bool temp_valid, int32_t temp_milli_c)
{
    if (fresh_half > HALF_MAX) {
        fresh_half = HALF_MAX;
    }
    if (!st->have) {
        set_estimate(st, fresh_half, mv);
        return BAT_PCT_FIRST;
    }
    if (mv >= pol->new_cell_mv && (uint32_t)mv >= (uint32_t)st->mv + pol->new_cell_rise_mv) {
        set_estimate(st, fresh_half, mv);
        return BAT_PCT_NEW_CELL;
    }
    if (fresh_half >= st->half) {
        run_reset(st);                  /* a reading at/above the estimate ends the run */
        return BAT_PCT_SAME;
    }

    if (st->run_count == 0 || fresh_half > st->run_best) {
        st->run_best = fresh_half;
    }
    if (st->run_count < UINT8_MAX) {
        st->run_count++;
    }
    if (temp_valid && temp_milli_c < pol->cold_milli_c) {
        st->run_cold = true;
    }
    uint8_t need = st->run_cold ? pol->cold_confirm : pol->warm_confirm;
    if (need == 0) {
        need = 1;
    }
    if (st->run_count < need) {
        return BAT_PCT_SAME;
    }
    set_estimate(st, st->run_best, mv);   /* every reading of the run is below the old estimate */
    return BAT_PCT_LOWERED;
}

uint8_t bat_pct_report_half(const bat_pct_policy_t *pol, uint8_t half)
{
    if (half > HALF_MAX) {
        half = HALF_MAX;
    }
    unsigned step = pol->step_pct ? pol->step_pct * 2u : 1u;
    if (step > HALF_MAX) {
        step = HALF_MAX;
    }
    unsigned q = ((half + step - 1u) / step) * step;
    return (uint8_t)(q > HALF_MAX ? HALF_MAX : q);
}
