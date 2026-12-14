def optimize_dsm_lp(frame, config, appliances):
    """Part A: continuous household LP, equations (A1)-(A9) of worksheet 01.

    frame: one row per hour with buy_eur_kwh, sell_eur_kwh, temperature_c,
    cop_room, cop_water, comfort_min_c, comfort_max_c, base_kw, pv_kw, dhw_kwh,
    ev_home, ev_trip_kwh. Appliances run at default_start_h (fixed load).
    Return dict: schedule DataFrame with import_kw, export_kw, pv_used_kw,
    hp_room_kw, hp_water_kw, battery_charge_kw, battery_discharge_kw, ev_kw,
    appliance_kw; battery_kwh/water_kwh/room_c/ev_kwh arrays of length horizon+1;
    cost_eur, violation (maximum row violation), status.
    Raise ValueError for invalid inputs and RuntimeError if the LP is infeasible.
    """
    raise NotImplementedError("Formulate the continuous hourly LP")
