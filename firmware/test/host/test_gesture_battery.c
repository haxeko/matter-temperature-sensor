/*
 * Tests for the USER button gestures (short / triple / long-press reset)
 * and for the battery level model.
 */
#include "battery_model.h"
#include "battery_pct.h"
#include "button_gesture.h"
#include "test_harness.h"

/* Drive the recognizer like the firmware does: tick at every deadline. */
typedef struct {
    bg_state_t s;
    uint32_t t;
    bg_event_t log[16];
    int n;
} sim_t;

static void sim_init(sim_t *m, uint32_t start)
{
    bg_init(&m->s, NULL);
    m->t = start;
    m->n = 0;
}

static void record(sim_t *m, bg_event_t e)
{
    if (e != BG_EVT_NONE && m->n < 16) {
        m->log[m->n++] = e;
    }
}

/* Advance time to t_target, firing ticks at each deadline on the way. */
static void advance(sim_t *m, uint32_t dt)
{
    uint32_t target = m->t + dt;
    uint32_t d;
    while (bg_next_deadline(&m->s, &d) && (int32_t)(d - target) <= 0) {
        if ((int32_t)(d - m->t) > 0) {
            m->t = d;
        }
        record(m, bg_on_tick(&m->s, m->t));
    }
    m->t = target;
}

static void press(sim_t *m) { record(m, bg_on_press(&m->s, m->t)); }
static void release(sim_t *m) { record(m, bg_on_release(&m->s, m->t)); }

static void click(sim_t *m, uint32_t hold, uint32_t gap)
{
    press(m);
    advance(m, hold);
    release(m);
    advance(m, gap);
}

static void test_short_press(void)
{
    sim_t m;
    sim_init(&m, 1000);
    click(&m, 120, 2000);
    CHECK_EQ_INT(m.n, 1);
    CHECK_EQ_INT(m.log[0], BG_EVT_SHORT);
}

static void test_triple_press(void)
{
    sim_t m;
    sim_init(&m, 5000);
    click(&m, 100, 250);
    click(&m, 100, 250);
    press(&m);
    advance(&m, 100);
    release(&m);                                   /* 3rd release at +800 ms */
    advance(&m, 3000);
    CHECK_EQ_INT(m.n, 1);
    CHECK_EQ_INT(m.log[0], BG_EVT_TRIPLE);         /* no extra SHORT afterwards */
}

static void test_triple_too_slow_is_ignored(void)
{
    sim_t m;
    sim_init(&m, 0);
    click(&m, 400, 700);
    click(&m, 400, 700);
    press(&m);
    advance(&m, 400);
    release(&m);                                   /* 3rd release at 2.6 s > 2 s */
    advance(&m, 3000);
    CHECK_EQ_INT(m.n, 1);
    CHECK_EQ_INT(m.log[0], BG_EVT_IGNORED);
}

static void test_double_click_is_not_a_short_press(void)
{
    sim_t m;
    sim_init(&m, 0);
    click(&m, 100, 200);
    click(&m, 100, 3000);
    CHECK_EQ_INT(m.n, 1);
    CHECK_EQ_INT(m.log[0], BG_EVT_IGNORED);
}

static void test_long_press_reset_on_release(void)
{
    sim_t m;
    sim_init(&m, 100);
    press(&m);
    advance(&m, 9999);
    CHECK_EQ_INT(m.n, 0);                          /* nothing before 10 s */
    advance(&m, 1);
    CHECK_EQ_INT(m.n, 1);
    CHECK_EQ_INT(m.log[0], BG_EVT_LONG_ARMED);     /* feedback, no reset yet */
    advance(&m, 2000);
    release(&m);
    CHECK_EQ_INT(m.n, 2);
    CHECK_EQ_INT(m.log[1], BG_EVT_LONG_RELEASED);  /* reset only on release */
}

static void test_stuck_button_never_resets(void)
{
    sim_t m;
    sim_init(&m, 0);
    press(&m);
    advance(&m, 61000);
    release(&m);
    advance(&m, 5000);
    CHECK_EQ_INT(m.n, 2);
    CHECK_EQ_INT(m.log[0], BG_EVT_LONG_ARMED);
    CHECK_EQ_INT(m.log[1], BG_EVT_LONG_CANCELLED);
}

static void test_long_release_without_ticks(void)
{
    bg_state_t s;
    bg_init(&s, NULL);
    CHECK_EQ_INT(bg_on_press(&s, 0), BG_EVT_NONE);
    CHECK_EQ_INT(bg_on_release(&s, 10500), BG_EVT_LONG_RELEASED);
    CHECK_EQ_INT(bg_on_press(&s, 20000), BG_EVT_NONE);
    CHECK_EQ_INT(bg_on_release(&s, 90000), BG_EVT_LONG_CANCELLED);
}

static void test_medium_press_and_glitch(void)
{
    sim_t m;
    sim_init(&m, 0);
    click(&m, 3000, 2000);                         /* 3 s: neither click nor reset */
    CHECK_EQ_INT(m.n, 1);
    CHECK_EQ_INT(m.log[0], BG_EVT_IGNORED);
    sim_init(&m, 0);
    click(&m, 10, 2000);                           /* 10 ms glitch: dropped */
    CHECK_EQ_INT(m.n, 0);
}

static void test_click_then_long_press_is_reset_only(void)
{
    sim_t m;
    sim_init(&m, 0);
    click(&m, 100, 300);
    press(&m);
    advance(&m, 10500);
    release(&m);
    CHECK_EQ_INT(m.n, 2);
    CHECK_EQ_INT(m.log[0], BG_EVT_LONG_ARMED);
    CHECK_EQ_INT(m.log[1], BG_EVT_LONG_RELEASED);
}

static void test_counter_wraparound(void)
{
    sim_t m;
    sim_init(&m, 0xFFFFFF00u);                     /* ms counter wraps during the gesture */
    click(&m, 100, 250);
    click(&m, 100, 250);
    click(&m, 100, 3000);
    CHECK_EQ_INT(m.n, 1);
    CHECK_EQ_INT(m.log[0], BG_EVT_TRIPLE);
}

/* ----------------------------------------------------------------- battery */

static void test_percent_table(void)
{
    CHECK_EQ_INT(bat_half_percent_from_cell_mv(3300), 200);
    CHECK_EQ_INT(bat_half_percent_from_cell_mv(3050), 200);
    CHECK_EQ_INT(bat_half_percent_from_cell_mv(2900), 100);
    CHECK_EQ_INT(bat_half_percent_from_cell_mv(2300), 0);
    CHECK_EQ_INT(bat_half_percent_from_cell_mv(1800), 0);
    CHECK_EQ_INT(bat_half_percent_from_cell_mv(2925), 120);   /* midway 50..70 % */
    uint8_t prev = 255;
    int monotonic = 1;
    for (uint32_t mv = 2200; mv <= 3200; mv += 5) {
        uint8_t p = bat_half_percent_from_cell_mv(mv);
        if (prev != 255 && p < prev) {
            monotonic = 0;
        }
        prev = p;
    }
    CHECK(monotonic);
}

static bat_pack_t pack_of(uint32_t mv)
{
    const uint32_t cells[BAT_CELL_COUNT] = {mv};
    bat_pack_t p;
    bat_pack_from_cells(&p, cells, 1500);
    return p;
}

static void test_pack_aggregate(void)
{
    CHECK_EQ_INT(BAT_CELL_COUNT, 1);             /* Rev B: one CR2450 */
    bat_pack_t p = pack_of(2900);                /* 50 % */
    CHECK_EQ_INT(p.cells_present, 1);
    CHECK(p.present[0]);
    CHECK_EQ_INT(p.best_mv, 2900);
    CHECK_EQ_INT(p.cell_half_pct[0], 100);
    CHECK_EQ_INT(p.pack_half_pct, 100);          /* one cell: the pack is that cell */
    p = pack_of(3050);
    CHECK_EQ_INT(p.pack_half_pct, 200);
    p = pack_of(1499);                           /* below the present threshold */
    CHECK_EQ_INT(p.cells_present, 0);
    CHECK(!p.present[0]);
    CHECK_EQ_INT(p.best_mv, 0);
    CHECK_EQ_INT(p.pack_half_pct, 0);
    p = pack_of(1500);                           /* the threshold itself counts as present */
    CHECK_EQ_INT(p.cells_present, 1);
    p = pack_of(70000);                          /* out-of-range reading saturates */
    CHECK_EQ_INT(p.cell_mv[0], 0xFFFF);
}

static void test_pack_level(void)
{
    const bat_policy_t pol = BAT_POLICY_INIT(1500, 40, 20);
    bat_state_t st = {0};
    bat_pack_t p = pack_of(3050);
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_OK);
    p = pack_of(2850);                           /* 35 % < 40 % */
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_WARNING);
    p = pack_of(2875);                           /* 42.5 %: inside hysteresis */
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_WARNING);
    p = pack_of(2900);                           /* 50 % >= 45 % exit */
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_OK);
    p = pack_of(2700);                           /* 12 % < 20 % */
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_CRITICAL);
    p = pack_of(2800);                           /* 25 % >= 25 % exit, cell >= 2650 mV: WARNING */
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_WARNING);
    p = pack_of(2590);                           /* cell below 2600 mV */
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_CRITICAL);
    p = pack_of(3100);                           /* new cell */
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_OK);
    p = pack_of(0);                              /* reading fault while running */
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_CRITICAL);
    p = pack_of(3100);
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_OK);
    bat_state_t st2 = {0};
    p = pack_of(2400);                           /* first reading on a worn cell */
    CHECK_EQ_INT(bat_pack_update(&st2, &pol, &p), BAT_LEVEL_CRITICAL);
    bat_state_t st3 = {0};
    p = pack_of(2875);                           /* first reading inside the hysteresis band */
    CHECK_EQ_INT(bat_pack_update(&st3, &pol, &p), BAT_LEVEL_OK);
}

/* CR123A: its own table and thresholds (the H2W-123 board). */
static void test_cr123a_table_and_level(void)
{
    CHECK_EQ_INT(bat_half_percent(BAT_CELL_CR123A, 3200), 200);
    CHECK_EQ_INT(bat_half_percent(BAT_CELL_CR123A, 3000), 200);
    CHECK_EQ_INT(bat_half_percent(BAT_CELL_CR123A, 2900), 72);     /* 36 %: end of the plateau */
    CHECK_EQ_INT(bat_half_percent(BAT_CELL_CR123A, 2650), 20);     /* 10 % */
    CHECK_EQ_INT(bat_half_percent(BAT_CELL_CR123A, 2000), 0);
    CHECK_EQ_INT(bat_half_percent(BAT_CELL_CR123A, 1700), 0);
    CHECK_EQ_INT(bat_half_percent(BAT_CELL_CR2450, 2900), 100);    /* the coin table is untouched */
    uint8_t prev = 255;
    int monotonic = 1;
    for (uint32_t mv = 1900; mv <= 3300; mv += 5) {
        uint8_t p = bat_half_percent(BAT_CELL_CR123A, mv);
        if (prev != 255 && p < prev) {
            monotonic = 0;
        }
        prev = p;
    }
    CHECK(monotonic);

    const bat_policy_t pol = BAT_POLICY_INIT_CR123A(1500, 20, 8);
    CHECK_EQ_INT(pol.cell, BAT_CELL_CR123A);
    const bat_policy_t coin = BAT_POLICY_INIT(1500, 40, 20);
    CHECK_EQ_INT(coin.cell, BAT_CELL_CR2450);
    const uint32_t plateau[BAT_CELL_COUNT] = {2920};
    bat_pack_t p;
    bat_pack_from_cells_for(&p, plateau, &pol);
    CHECK_EQ_INT(p.cells_present, 1);
    CHECK(p.pack_half_pct > 72 && p.pack_half_pct < 140);            /* somewhere on the plateau */
    bat_state_t st = {0};
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_OK);
    const uint32_t knee[BAT_CELL_COUNT] = {2780};                   /* ~19.6 % < 20 % */
    bat_pack_from_cells_for(&p, knee, &pol);
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_WARNING);
    const uint32_t low[BAT_CELL_COUNT] = {2600};                    /* ~8.3 %: still Warning */
    bat_pack_from_cells_for(&p, low, &pol);
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_WARNING);
    const uint32_t empty[BAT_CELL_COUNT] = {2490};                  /* below 2500 mV */
    bat_pack_from_cells_for(&p, empty, &pol);
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_CRITICAL);
    const uint32_t fresh[BAT_CELL_COUNT] = {3100};
    bat_pack_from_cells_for(&p, fresh, &pol);
    CHECK_EQ_INT(bat_pack_update(&st, &pol, &p), BAT_LEVEL_OK);
    /* the policy-based call with a coin policy equals the plain one */
    const uint32_t c[BAT_CELL_COUNT] = {2900};
    bat_pack_from_cells_for(&p, c, &coin);
    CHECK_EQ_INT(p.pack_half_pct, 100);
}

/* ---- reported percentage (battery_pct.h) -------------------------------- */

static const bat_pct_policy_t k_pct = {
    .new_cell_mv = 2950, .new_cell_rise_mv = 50, .cold_milli_c = 10000,
    .warm_confirm = 2, .cold_confirm = 4, .step_pct = 10,
};

#define WARM true, 22000
#define COLD true, 2000
#define NO_T false, 0

static void test_pct_first_and_monotonic(void)
{
    bat_pct_state_t s;
    bat_pct_init(&s);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 140, 2925, WARM), BAT_PCT_FIRST);
    CHECK_EQ_INT(s.half, 140);
    /* Higher readings (warm afternoon, rested cell) never raise it. */
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 180, 2940, WARM), BAT_PCT_SAME);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 200, 2949, NO_T), BAT_PCT_SAME);  /* below new-cell voltage */
    CHECK_EQ_INT(s.half, 140);
}

static void test_pct_needs_two_low_readings(void)
{
    bat_pct_state_t s;
    bat_pct_restore(&s, 140, 2925);
    /* One low reading (radio burst) does nothing. */
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 60, 2880, WARM), BAT_PCT_SAME);
    CHECK_EQ_INT(s.half, 140);
    /* A reading back at/above the estimate ends the run. */
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 140, 2925, WARM), BAT_PCT_SAME);
    CHECK_EQ_INT(s.run_count, 0);
    /* Two in a row: lowered, but only to the higher of the two. */
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 100, 2910, WARM), BAT_PCT_SAME);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 90, 2905, NO_T), BAT_PCT_LOWERED);
    CHECK_EQ_INT(s.half, 100);
    CHECK_EQ_INT(s.mv, 2905);
    CHECK_EQ_INT(s.run_count, 0);
}

static void test_pct_cold_readings(void)
{
    bat_pct_state_t s;
    bat_pct_restore(&s, 140, 2925);
    /* Cold: four consecutive low readings, then the best of them. */
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 70, 2890, COLD), BAT_PCT_SAME);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 90, 2900, WARM), BAT_PCT_SAME);  /* run already cold */
    CHECK(s.run_cold);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 60, 2885, COLD), BAT_PCT_SAME);
    CHECK_EQ_INT(s.half, 140);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 80, 2895, COLD), BAT_PCT_LOWERED);
    CHECK_EQ_INT(s.half, 90);
    /* A device that stays cold keeps updating, once per four readings. */
    for (int i = 0; i < 3; i++) {
        CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 50, 2880, COLD), BAT_PCT_SAME);
    }
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 40, 2875, COLD), BAT_PCT_LOWERED);
    CHECK_EQ_INT(s.half, 50);
}

static void test_pct_new_cell(void)
{
    bat_pct_state_t s;
    bat_pct_restore(&s, 30, 2780);                 /* nearly empty cell, saved before the swap */
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 200, 3010, NO_T), BAT_PCT_NEW_CELL);
    CHECK_EQ_INT(s.half, 200);
    CHECK_EQ_INT(s.mv, 3010);
    /* Enough voltage but not enough rise: same cell re-seated, no jump. */
    bat_pct_restore(&s, 180, 2960);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 200, 3000, WARM), BAT_PCT_SAME);
    CHECK_EQ_INT(s.half, 180);
    /* Enough rise but below the new-cell voltage: a half-used cell, no jump. */
    bat_pct_restore(&s, 30, 2780);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 72, 2900, WARM), BAT_PCT_SAME);
    CHECK_EQ_INT(s.half, 30);
    /* A new cell also clears a pending run. */
    bat_pct_restore(&s, 100, 2905);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 80, 2895, COLD), BAT_PCT_SAME);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 200, 3020, COLD), BAT_PCT_NEW_CELL);
    CHECK_EQ_INT(s.run_count, 0);
}

static void test_pct_report_steps(void)
{
    CHECK_EQ_INT(bat_pct_report_half(&k_pct, 200), 200);
    CHECK_EQ_INT(bat_pct_report_half(&k_pct, 181), 200);   /* 90.5 % -> 100 % */
    CHECK_EQ_INT(bat_pct_report_half(&k_pct, 180), 180);   /* 90 %   -> 90 %  */
    CHECK_EQ_INT(bat_pct_report_half(&k_pct, 37), 40);     /* 18.5 % -> 20 %  */
    CHECK_EQ_INT(bat_pct_report_half(&k_pct, 1), 20);      /* 0.5 %  -> 10 %  */
    CHECK_EQ_INT(bat_pct_report_half(&k_pct, 0), 0);
    CHECK_EQ_INT(bat_pct_report_half(&k_pct, 255), 200);
    bat_pct_policy_t p = k_pct;
    p.step_pct = 1;
    CHECK_EQ_INT(bat_pct_report_half(&p, 141), 142);       /* whole percent */
    p.step_pct = 25;
    CHECK_EQ_INT(bat_pct_report_half(&p, 101), 150);
    p.step_pct = 3;
    CHECK_EQ_INT(bat_pct_report_half(&p, 199), 200);       /* capped at 100 % */
}

static void test_pct_restore_clamps(void)
{
    bat_pct_state_t s;
    bat_pct_restore(&s, 250, 3100);
    CHECK(s.have);
    CHECK_EQ_INT(s.half, 200);
    CHECK_EQ_INT(bat_pct_update(&s, &k_pct, 255, 3100, WARM), BAT_PCT_SAME);
}

void test_gesture_all(void)
{
    run_test("button: short press", test_short_press);
    run_test("button: triple press within 2 s", test_triple_press);
    run_test("button: slow triple ignored", test_triple_too_slow_is_ignored);
    run_test("button: double click ignored", test_double_click_is_not_a_short_press);
    run_test("button: >=10 s hold resets on release", test_long_press_reset_on_release);
    run_test("button: stuck button cancels reset", test_stuck_button_never_resets);
    run_test("button: long release without ticks", test_long_release_without_ticks);
    run_test("button: medium press / glitch", test_medium_press_and_glitch);
    run_test("button: click then long press", test_click_then_long_press_is_reset_only);
    run_test("button: ms counter wrap-around", test_counter_wraparound);
}

void test_battery_all(void)
{
    run_test("battery: percent table monotonic", test_percent_table);
    run_test("battery: one-cell pack / missing reading", test_pack_aggregate);
    run_test("battery: pack charge level hysteresis", test_pack_level);
    run_test("battery: CR123A table and levels", test_cr123a_table_and_level);
    run_test("battery %: first reading, never rises", test_pct_first_and_monotonic);
    run_test("battery %: two low readings to lower", test_pct_needs_two_low_readings);
    run_test("battery %: cold readings", test_pct_cold_readings);
    run_test("battery %: new cell detection", test_pct_new_cell);
    run_test("battery %: published steps", test_pct_report_steps);
    run_test("battery %: restore clamps", test_pct_restore_clamps);
}
