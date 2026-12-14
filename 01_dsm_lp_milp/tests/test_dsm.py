"""Public tests for exercises 01 and 04: household DSM LP (Part A) and MILP (Part B).

The instances are built in code, so the tests run in every student package.
"""
import copy
import itertools
import os
from pathlib import Path
import sys
import unittest
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# Reference solution in the instructor repository, templates in a student package.
SOLUTIONS = ROOT/"lecturer"/"solutions"
DEFAULT = SOLUTIONS if SOLUTIONS.is_dir() else ROOT/"student_templates"
sys.path.insert(0, os.environ.get("MOPES_SOLUTION_DIR", str(DEFAULT)))
# The provided linear_model.py: next to the templates in a package, in support/ in the repository.
sys.path += [str(ROOT/"student_templates"), str(ROOT/"support")]
from dsm_lp import optimize_dsm_lp
from dsm_milp import optimize_dsm_milp

TOL = 1e-5
CONFIG = dict(grid_kw=20, battery_kw=3, battery_kwh=8, battery_initial_kwh=4,
              battery_wear_eur_kwh=.005, battery_charge_eff=.95, battery_discharge_eff=.95,
              hp_kw=5, hp_min_kw=1.5, hp_start_kw=2.5, hp_ramp_kw_h=1.5,
              hp_min_on_h=2, hp_min_off_h=1, hp_max_starts=6,
              water_kwh=12, water_initial_kwh=6, water_loss_fraction=.01,
              room_retention=.96, room_gain_c_per_kwh=.18, room_initial_c=21,
              ev_capacity_kwh=60, ev_initial_kwh=24, ev_min_kwh=10,
              ev_kw=11, ev_min_kw=4.2, ev_charge_eff=.92)
APPLIANCES = pd.DataFrame({"appliance_id": ["washer", "washer", "dishwasher", "dishwasher"],
                           "earliest_start_h": [8, 8, 12, 12], "latest_end_h": [21, 21, 24, 24],
                           "default_start_h": [18, 18, 20, 20], "step_h": [0, 1, 0, 1],
                           "kw": [2.0, .5, 1.8, .3]})
NO_APPLIANCE = pd.DataFrame({"appliance_id": ["none"], "earliest_start_h": [0], "latest_end_h": [1],
                             "default_start_h": [0], "step_h": [0], "kw": [0.]})


def winter_day():
    h = np.arange(24)
    return pd.DataFrame({
        "hour": h, "temperature_c": 2 + 3*np.sin(2*np.pi*(h-9)/24),
        "buy_eur_kwh": .3 + .06*((h >= 17) & (h <= 20)) - .04*(h <= 5),
        "sell_eur_kwh": .078, "cop_room": 3.1, "cop_water": 2.3,
        "comfort_min_c": np.where((h >= 6) & (h < 22), 20., 18.), "comfort_max_c": 23.,
        "base_kw": .3 + .5*((h >= 17) & (h <= 21)),
        "pv_kw": np.clip(2*np.sin(np.pi*(h-8)/8), 0, None)*((h >= 8) & (h <= 16)),
        "dhw_kwh": .1 + 1.2*(h == 6) + .8*(h == 19),
        "ev_home": ((h < 7) | (h >= 17)).astype(int), "ev_trip_kwh": 12.*(h == 7),
        "hp_blocked": ((h == 11) | (h == 18) | (h == 19)).astype(int)})


def flat(n, **columns):
    frame = pd.DataFrame({"hour": np.arange(n), "temperature_c": 21., "buy_eur_kwh": 1., "sell_eur_kwh": 0.,
                          "cop_room": 3., "cop_water": 3., "comfort_min_c": 15., "comfort_max_c": 30.,
                          "base_kw": 0., "pv_kw": 0., "dhw_kwh": 0., "ev_home": 1, "ev_trip_kwh": 0.,
                          "hp_blocked": 0})
    for key, value in columns.items():
        frame[key] = value
    return frame


def quiet_config(**updates):
    """Lossless room and tank, no battery, nothing to do unless a test asks for it."""
    c = dict(CONFIG, battery_kwh=0, battery_initial_kwh=0, water_initial_kwh=0, water_loss_fraction=0,
             room_retention=1, ev_initial_kwh=0, ev_min_kwh=0, battery_charge_eff=1, battery_discharge_eff=1)
    c.update(updates)
    return c


class Common:
    """Checks every solution must satisfy, LP and MILP alike."""

    def check_states(self, f, c, appliances, r, eta_c=1, eta_d=1):
        s = r["schedule"]
        hp = s.hp_room_kw + s.hp_water_kw
        np.testing.assert_allclose(s.import_kw - s.export_kw + s.pv_used_kw + s.battery_discharge_kw,
            f.base_kw + s.appliance_kw + hp + s.battery_charge_kw + s.ev_kw, atol=TOL)
        B, W, T, S = (np.asarray(r[k]) for k in ("battery_kwh", "water_kwh", "room_c", "ev_kwh"))
        for values in (B, W, T, S):
            self.assertEqual(len(values), len(f)+1)
        np.testing.assert_allclose(np.diff(B), eta_c*s.battery_charge_kw - s.battery_discharge_kw/eta_d, atol=TOL)
        np.testing.assert_allclose(W[1:], (1-c["water_loss_fraction"])*W[:-1] + f.cop_water*s.hp_water_kw - f.dhw_kwh, atol=TOL)
        np.testing.assert_allclose(T[1:], c["room_retention"]*T[:-1] + (1-c["room_retention"])*f.temperature_c
                                   + c["room_gain_c_per_kwh"]*f.cop_room*s.hp_room_kw, atol=TOL)
        np.testing.assert_allclose(np.diff(S), c["ev_charge_eff"]*s.ev_kw - f.ev_trip_kwh, atol=TOL)
        for values, key in ((B, "battery_initial_kwh"), (W, "water_initial_kwh"), (T, "room_initial_c"), (S, "ev_initial_kwh")):
            self.assertAlmostEqual(values[0], c[key], places=5)
            self.assertGreaterEqual(values[-1], c[key]-TOL)
        self.assertTrue((T[1:] >= f.comfort_min_c-TOL).all() and (T[1:] <= f.comfort_max_c+TOL).all())
        self.assertTrue((S >= c["ev_min_kwh"]-TOL).all() and (S <= c["ev_capacity_kwh"]+TOL).all())
        self.assertTrue((B >= -TOL).all() and (B <= c["battery_kwh"]+TOL).all())
        self.assertTrue((W >= -TOL).all() and (W <= c["water_kwh"]+TOL).all())
        self.assertTrue((s.to_numpy() >= -TOL).all())
        self.assertTrue((hp <= c["hp_kw"]+TOL).all())
        self.assertTrue((s.ev_kw <= f.ev_home*c["ev_kw"]+TOL).all())
        self.assertTrue((s.pv_used_kw <= f.pv_kw+TOL).all())
        self.assertLessEqual(s[["import_kw", "export_kw"]].to_numpy().max(), c["grid_kw"]+TOL)
        cost = (s.import_kw*f.buy_eur_kwh - s.export_kw*f.sell_eur_kwh
                + c["battery_wear_eur_kwh"]*(s.battery_charge_kw + s.battery_discharge_kw)).sum()
        self.assertAlmostEqual(cost, r["cost_eur"], places=5)


class LinearProgram(Common, unittest.TestCase):
    def test_analytic_ev(self):
        # The car leaves in hour 2 and needs 1 kWh; charging is cheapest in hour 0.
        f = flat(3, buy_eur_kwh=[1., 4., 4.], ev_home=[1, 1, 0], ev_trip_kwh=[0, 0, 1.])
        r = optimize_dsm_lp(f, quiet_config(ev_charge_eff=1, battery_wear_eur_kwh=0), NO_APPLIANCE)
        self.assertAlmostEqual(r["cost_eur"], 1, places=6)
        self.assertAlmostEqual(r["schedule"].ev_kw.iloc[0], 1, places=6)
        self.assertLess(r["violation"], 1e-7)

    def test_default_appliance_start(self):
        r = optimize_dsm_lp(flat(4), quiet_config(), NO_APPLIANCE.assign(
            latest_end_h=4, default_start_h=1, kw=2.))
        np.testing.assert_allclose(r["schedule"].appliance_kw, [0, 2, 0, 0], atol=TOL)
        self.assertAlmostEqual(r["cost_eur"], 2, places=6)

    def test_full_day_states(self):
        f = winter_day()
        r = optimize_dsm_lp(f, CONFIG, APPLIANCES)
        self.check_states(f, CONFIG, APPLIANCES, r)
        np.testing.assert_allclose(r["schedule"].appliance_kw.iloc[[18, 19, 20, 21]], [2, .5, 1.8, .3], atol=TOL)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            optimize_dsm_lp(flat(2, sell_eur_kwh=2.), quiet_config(), NO_APPLIANCE)
        with self.assertRaises(ValueError):
            optimize_dsm_lp(flat(2, ev_trip_kwh=[1., 0.]), quiet_config(), NO_APPLIANCE)
        with self.assertRaises(RuntimeError) as raised:  # car must drive 5 kWh but can never charge
            optimize_dsm_lp(flat(2, ev_home=[0, 0], ev_trip_kwh=[5., 0.]), quiet_config(), NO_APPLIANCE)
        self.assertNotIsInstance(raised.exception, NotImplementedError)


class MixedIntegerProgram(Common, unittest.TestCase):
    def test_appliance_exhaustive(self):
        prices = np.array([3., 1., 2., 5.])
        profile = np.array([1., .5])
        appliance = pd.DataFrame({"appliance_id": ["a", "a"], "earliest_start_h": [0, 0], "latest_end_h": [4, 4],
                                  "default_start_h": [0, 0], "step_h": [0, 1], "kw": profile})
        r = optimize_dsm_milp(flat(4, buy_eur_kwh=prices), quiet_config(), appliance)
        best = min(prices[s:s+2]@profile for s in range(3))
        self.assertAlmostEqual(r["cost_eur"], best, places=6)
        self.assertEqual(r["appliance_start"], {"a": 1})
        self.assertTrue(r["optimal"])

    def test_ev_minimum_power(self):
        # 1 kWh is needed, but the wallbox runs at >= 4.2 kW or not at all.
        f = flat(3, buy_eur_kwh=[1., 2., 3.], ev_home=[1, 1, 0], ev_trip_kwh=[0, 0, 1.])
        r = optimize_dsm_milp(f, quiet_config(ev_charge_eff=1, battery_wear_eur_kwh=0), NO_APPLIANCE)
        ev = r["schedule"].ev_kw.to_numpy()
        self.assertTrue(np.all((ev < TOL) | (ev >= 4.2-TOL)))
        self.assertAlmostEqual(r["cost_eur"], 4.2, places=5)
        np.testing.assert_array_equal(r["ev_on"], [1, 0, 0])

    def test_blocked_hours_make_heating_infeasible(self):
        cold = flat(3, temperature_c=-10., comfort_min_c=20., hp_blocked=1)
        with self.assertRaises(RuntimeError) as raised:
            optimize_dsm_milp(cold, quiet_config(room_retention=.9), NO_APPLIANCE)
        self.assertNotIsInstance(raised.exception, NotImplementedError)

    def test_full_day_operating_rules(self):
        f, c = winter_day(), CONFIG
        r = optimize_dsm_milp(f, c, APPLIANCES)
        self.assertTrue(r["optimal"])
        self.check_states(f, c, APPLIANCES, r, c["battery_charge_eff"], c["battery_discharge_eff"])
        s, on = r["schedule"], np.asarray(r["hp_on"])
        hp = (s.hp_room_kw + s.hp_water_kw).to_numpy()
        self.assertTrue(np.all(on*f.hp_blocked == 0))
        self.assertFalse(np.any((s.hp_room_kw > TOL) & (s.hp_water_kw > TOL)))
        self.assertTrue(np.all(np.where(on == 1, hp >= c["hp_min_kw"]-TOL, hp <= TOL)))
        change = np.diff(np.r_[0, on])
        np.testing.assert_array_equal(r["hp_start"], (change > 0).astype(int))
        np.testing.assert_array_equal(r["hp_stop"], (change < 0).astype(int))
        self.assertLessEqual(int(np.sum(change > 0)), c["hp_max_starts"])
        for t in np.flatnonzero(change > 0):  # minimum run time unless the horizon ends
            self.assertTrue(np.all(on[t:t+c["hp_min_on_h"]] == 1))
        for t in np.flatnonzero(change < 0):
            self.assertTrue(np.all(on[t:t+c["hp_min_off_h"]] == 0))
        previous, previous_on = np.r_[0, hp[:-1]], np.r_[0, on[:-1]]
        self.assertTrue(np.all(hp - previous <= c["hp_ramp_kw_h"]*previous_on + c["hp_start_kw"]*(change > 0) + TOL))
        self.assertTrue(np.all(previous - hp <= c["hp_ramp_kw_h"]*on + c["hp_kw"]*(change < 0) + TOL))
        ev = s.ev_kw.to_numpy()
        self.assertTrue(np.all((ev < TOL) | (ev >= c["ev_min_kw"]-TOL)))
        self.assertLess(np.minimum(s.battery_charge_kw, s.battery_discharge_kw).max(), TOL)
        for name, rows in APPLIANCES.groupby("appliance_id"):
            start = r["appliance_start"][name]
            self.assertTrue(rows.earliest_start_h.iloc[0] <= start <= rows.latest_end_h.iloc[0] - len(rows))

    def test_equals_lp_when_integers_do_not_bind(self):
        # No battery, heat pump idle, tiny EV minimum power: MILP and LP coincide.
        f = flat(6, buy_eur_kwh=[1., 3., 2., 2., 5., 4.], ev_home=[1, 1, 1, 0, 0, 1], ev_trip_kwh=[0, 0, 0, 6., 0, 0])
        c = quiet_config(ev_min_kw=.1, ev_charge_eff=1, battery_wear_eur_kwh=0)
        self.assertAlmostEqual(optimize_dsm_milp(f, c, NO_APPLIANCE)["cost_eur"],
                               optimize_dsm_lp(f, c, NO_APPLIANCE)["cost_eur"], places=5)


if __name__ == "__main__":
    unittest.main()
