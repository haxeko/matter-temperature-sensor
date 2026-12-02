#include "battery_model.h"

#include <stddef.h>

typedef struct {
    uint16_t mv;
    uint8_t pct;
} curve_point_t;

/* CR123A, firmware 0.6.0: "plateau = 100 %".
 *
 * Source: the Panasonic CR123A datasheet graph (July 2024), continuous
 * discharge at 20 mA, 20 degC (about what the cell supplies while the chip is
 * awake for the measurement): 3000 mV 100 %, 2950 95 %, 2925 70 %, 2900 36 %,
 * 2870 29 %, 2820 23 %, 2750 17 %, 2650 10 %, 2500 5 %, 2250 1 %, 2000 0 %.
 * Between ~2.95 V and 2.90 V that curve is nearly flat (95 % .. 36 % in
 * 50 mV), so ADC error, temperature and load moved the published value by
 * whole 10 % steps at random times (seen on the first board: 100 % -> 90 %
 * overnight). Now everything at or above the knee (2900 mV) reads 100 %, and
 * below it the remaining part of the curve is rescaled to 100 .. 0 %
 * (percent of the 36 % left at the knee). This over-states the charge on the
 * plateau, as most commercial battery sensors do, but it only falls once the
 * voltage means something. ESTIMATE; colder cells read lower. */
static const curve_point_t k_curve_cr123a[] = {
    {2900, 100}, {2870, 81}, {2820, 64}, {2750, 47}, {2650, 28},
    {2500, 14},  {2250, 3},  {2000, 0},
};

static uint8_t curve_lookup(const curve_point_t *c, size_t n, uint32_t cell_mv)
{
    if (cell_mv >= c[0].mv) {
        return 200;
    }
    if (cell_mv <= c[n - 1].mv) {
        return 0;
    }
    for (size_t i = 1; i < n; i++) {
        if (cell_mv >= c[i].mv) {
            /* Linear interpolation between point i (lower) and i-1 (upper). */
            uint32_t v0 = c[i].mv, v1 = c[i - 1].mv;
            uint32_t p0 = c[i].pct * 2u, p1 = c[i - 1].pct * 2u;
            uint32_t half = p0 + ((cell_mv - v0) * (p1 - p0) + (v1 - v0) / 2) / (v1 - v0);
            return (uint8_t)(half > 200 ? 200 : half);
        }
    }
    return 0;
}

uint8_t bat_half_percent(uint32_t cell_mv)
{
    return curve_lookup(k_curve_cr123a, sizeof(k_curve_cr123a) / sizeof(k_curve_cr123a[0]), cell_mv);
}

void bat_pack_from_cells(bat_pack_t *out, const uint32_t cell_mv[BAT_CELL_COUNT], const bat_policy_t *pol)
{
    uint32_t sum = 0;
    out->cells_present = 0;
    out->best_mv = 0;
    for (int i = 0; i < BAT_CELL_COUNT; i++) {
        uint32_t mv = cell_mv[i] > 0xFFFFu ? 0xFFFFu : cell_mv[i];
        out->cell_mv[i] = (uint16_t)mv;
        out->present[i] = mv >= pol->present_mv;
        out->cell_half_pct[i] = out->present[i] ? bat_half_percent(mv) : 0;
        if (out->present[i]) {
            out->cells_present++;
            if (mv > out->best_mv) {
                out->best_mv = (uint16_t)mv;
            }
        }
        sum += out->cell_half_pct[i];
    }
    out->pack_half_pct = (uint8_t)((sum + BAT_CELL_COUNT / 2) / BAT_CELL_COUNT);
}

static bool critical_now(const bat_policy_t *pol, const bat_pack_t *p)
{
    return p->cells_present == 0 || p->best_mv < pol->crit_cell_mv || p->pack_half_pct < pol->crit_enter_half;
}

static bat_level_t classify(const bat_policy_t *pol, const bat_pack_t *p)
{
    if (critical_now(pol, p)) {
        return BAT_LEVEL_CRITICAL;
    }
    if (p->cells_present < BAT_CELL_COUNT || p->pack_half_pct < pol->warn_enter_half) {
        return BAT_LEVEL_WARNING;
    }
    return BAT_LEVEL_OK;
}

bat_level_t bat_pack_update(bat_state_t *st, const bat_policy_t *pol, const bat_pack_t *p)
{
    if (!st->initialized) {
        st->initialized = true;
        st->level = classify(pol, p);
        return st->level;
    }
    const bool all_present = p->cells_present == BAT_CELL_COUNT;
    const bool ok_again = all_present && p->pack_half_pct >= pol->warn_exit_half;
    switch (st->level) {
    case BAT_LEVEL_OK:
        st->level = classify(pol, p);
        break;
    case BAT_LEVEL_WARNING:
        if (critical_now(pol, p)) {
            st->level = BAT_LEVEL_CRITICAL;
        } else if (ok_again) {
            st->level = BAT_LEVEL_OK;
        }
        break;
    case BAT_LEVEL_CRITICAL:
        if (ok_again && p->best_mv >= pol->crit_cell_exit_mv) {
            st->level = BAT_LEVEL_OK;          /* fresh cells inserted */
        } else if (p->cells_present > 0 && p->best_mv >= pol->crit_cell_exit_mv &&
                   p->pack_half_pct >= pol->crit_exit_half) {
            st->level = BAT_LEVEL_WARNING;
        }
        break;
    }
    return st->level;
}
