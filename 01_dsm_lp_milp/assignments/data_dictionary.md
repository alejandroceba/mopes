# Data dictionary

| File/field | Meaning and unit |
| --- | --- |
| `typical_days.csv` | 72 rows: three days × 24 hours, all inputs known |
| `day` | `winter_workday`, `spring_saturday`, `summer_workday` |
| `timestamp`, `hour`, `weekday` | source date in the simulated year; hour 0–23; Monday=0 through Sunday=6 |
| `temperature_c`, `irradiance_kw_m2` | outside temperature, °C; global irradiance, kW/m² |
| `buy_eur_kwh`, `sell_eur_kwh` | dynamic import price and feed-in payment, EUR/kWh; consumption is always more expensive; feed-in is 0 when the spot price is negative |
| `cop_room`, `cop_water` | exogenous heat-pump coefficients of performance for room heating and hot water, dimensionless |
| `comfort_min_c`, `comfort_max_c` | comfort band for the room temperature at the end of the hour, °C (night setback on heating days) |
| `hp_blocked` | 1 when the utility blocks the heat pump in this hour (announced day-ahead), else 0 |
| `base_kw` | electric base load without heat pump, EV, battery and the two appliances, kW |
| `pv_kw` | available PV power, kW; unused PV is curtailed |
| `dhw_kwh` | hot-water heat demand, thermal kWh per hour |
| `ev_home` | 1 when the EV is at home and plugged in, else 0 |
| `ev_trip_kwh` | energy the EV consumes on the trip that starts in this hour, kWh (nonzero only in the first away hour) |
| `appliances.csv` | one row per appliance and profile hour: `appliance_id`, `earliest_start_h`, `latest_end_h` (exclusive end), `default_start_h` (Part A), `step_h` (0, 1, …), `kw` |

`config.json`:

| Key | Value and unit |
| --- | --- |
| `grid_kw` | 20 kW import and export limit |
| `battery_kw`, `battery_kwh`, `battery_initial_kwh` | 3 kW, 8 kWh, 4 kWh |
| `battery_wear_eur_kwh` | 0.005 EUR per kWh charged or discharged |
| `battery_charge_eff`, `battery_discharge_eff` | 0.95 each (Part B only; Part A is lossless) |
| `hp_kw`, `hp_min_kw`, `hp_start_kw` | 5 kW electrical maximum, 1.5 kW minimum modulation, 2.5 kW maximum in a start hour (Part B) |
| `hp_ramp_kw_h` | 1.5 kW/h normal ramp of total heat-pump power (Part B) |
| `hp_min_on_h`, `hp_min_off_h`, `hp_max_starts` | 2 h, 1 h, 6 starts per day (Part B) |
| `water_kwh`, `water_initial_kwh`, `water_loss_fraction` | 12 kWh thermal, 6 kWh, 1 % per hour |
| `room_retention`, `room_gain_c_per_kwh`, `room_initial_c` | 0.96 per hour, 0.18 °C per thermal kWh, 21 °C |
| `ev_capacity_kwh`, `ev_initial_kwh`, `ev_min_kwh` | 60 kWh, 24 kWh, 10 kWh reserve |
| `ev_kw`, `ev_min_kw`, `ev_charge_eff` | 11 kW, 4.2 kW minimum (Part B), 0.92 |
| `time_limit_s` | 60 s solver time limit |
