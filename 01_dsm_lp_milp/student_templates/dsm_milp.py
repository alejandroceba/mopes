def optimize_dsm_milp(frame, config, appliances, time_limit=60):
    """Part B: household MILP of worksheet 01: (A1)-(A9) plus blocks B1-B4.

    Choose one formulation variant per operating rule (for example S1 or S2,
    U1, U2 or U3, R1, R2 or R3) and state your choice in the formulation.

    Same inputs as optimize_dsm_lp plus the binary column hp_blocked. Appliance
    start hours are decisions. Return the LP fields plus hp_on, hp_start, hp_stop,
    ev_on, battery_charging (integer arrays of length horizon), appliance_start
    ({appliance_id: start hour}), optimal (bool) and gap.
    The heat pump is off before hour 0; minimum run times end at the horizon.
    """
    raise NotImplementedError("Extend the LP with binary operating decisions")
