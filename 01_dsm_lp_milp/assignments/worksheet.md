# Exercise 1: Household demand-side management as LP and MILP

## Context and learning objective

A single-family household has 6 kWp of PV, an air-source heat pump for space heating and domestic hot water (DHW) with a 12 kWh thermal tank, an 8 kWh battery, an EV with an 11 kW wallbox, a washing machine and a dishwasher. Electricity is bought at a dynamic tariff (day-ahead spot price plus levies); feed-in is paid only in hours with a nonnegative spot price. Plan one day in hourly steps at minimum cost.

This exercise uses **given inputs**: `typical_days.csv` contains three days (winter workday, spring Saturday, summer workday) on which every quantity is known. There is no forecasting here; exercise 4 repeats the planning task with your own forecasts and reuses your code.

- **Part A:** continuous linear program (LP).
- **Part B:** mixed-integer linear program (MILP) with technical operating rules: ramps, minimum run and off times, unavailabilities, minimum charging power, and shiftable appliances.

The files are in `data/`; parameters are in `config.json`. The templates are `student_templates/dsm_lp.py` and `dsm_milp.py`. The helper `student_templates/linear_model.py` builds LP and MILP models for `scipy.optimize.milp` (solver HiGHS); `student_templates/linear_model_cheatsheet.md` shows its use. Calling SciPy directly is also allowed.

## 1. Inspect the inputs

*Notes*
Check units, 24 hours per day, and the hour index. Compare the three days: temperature, PV energy, base load, hot-water demand, EV absences and trip energy, hours without feed-in payment, comfort bands, and utility blocking hours (`hp_blocked`). Explain which flexibility each day offers before you optimize anything.

## 2. Part A: continuous LP

Hours are `t = 0..23`; states are defined at hour boundaries `t = 0..24`. All power variables are nonnegative and constant within an hour, so kW and kWh per hour are numerically equal.

Variables: grid import `g`, export `e`, used PV `v`, heat-pump electrical power for room heating `h_r` and hot water `h_w`, battery charging/discharging `c/d`, EV charging `q`. States: battery energy `B`, tank energy `W` (thermal kWh), room temperature `T`, EV state of charge `S`.

Minimize `sum_t(buy[t]*g[t] - sell[t]*e[t] + wear*(c[t] + d[t]))` subject to

```text
g - e + v + d = base + appliance_default + h_r + h_w + c + q          # energy balance
g, e <= grid_kw;  v <= pv;  h_r + h_w <= hp_kw;  c, d <= battery_kw;  q <= ev_kw*ev_home
0 <= B <= battery_kwh;  0 <= W <= water_kwh;  ev_min_kwh <= S <= ev_capacity_kwh
comfort_min[t] <= T[t+1] <= comfort_max[t]
B[t+1] = ...                                             # battery update; lossless in Part A
W[t+1] = ...                                             # water update
T[t+1] = ...                                             # temperature update
S[t+1] = ...                                             # EV update 
```

### Notation

Hours $t \in \mathcal{T} = \{0,\dots,23\}$ with $\Delta t = 1\,\mathrm{h}$; states are defined at the hour boundaries $t = 0,\dots,24$. Input columns are indexed by $t$; scalar parameters come from `config.json`.

| Symbol | Meaning | Column or key |
| --- | --- | --- |
| $p^{\mathrm{buy}}_t,\ p^{\mathrm{sell}}_t$ | import price, feed-in payment | `buy_eur_kwh`, `sell_eur_kwh` |
| $L_t,\ L^{\mathrm{app}}_t$ | base load, appliance load | `base_kw`, from `appliances.csv` |
| $\Pi_t$ | available PV power | `pv_kw` |
| $Q_t$ | hot-water heat demand | `dhw_kwh` |
| $\vartheta_t$ | outside temperature | `temperature_c` |
| $\mathrm{COP}^{r}_t,\ \mathrm{COP}^{w}_t$ | coefficients of performance, room and water | `cop_room`, `cop_water` |
| $\underline{T}_t,\ \overline{T}_t$ | comfort band | `comfort_min_c`, `comfort_max_c` |
| $a_t,\ E_t$ | EV at home (0/1), trip energy | `ev_home`, `ev_trip_kwh` |
| $\beta_t$ | heat pump blocked (0/1) | `hp_blocked` |
| $\overline{G}$ | grid import and export limit | `grid_kw` |
| $\overline{P}^{B},\ \overline{B},\ B^{0}$ | battery power, capacity, initial energy | `battery_kw`, `battery_kwh`, `battery_initial_kwh` |
| $c^{\mathrm{wear}},\ \eta^{c},\ \eta^{d}$ | wear cost, charge and discharge efficiency | `battery_wear_eur_kwh`, `battery_charge_eff`, `battery_discharge_eff` |
| $\overline{P}^{HP},\ \underline{P}^{HP},\ P^{\mathrm{st}},\ R$ | heat-pump maximum, minimum, start-hour limit, ramp | `hp_kw`, `hp_min_kw`, `hp_start_kw`, `hp_ramp_kw_h` |
| $U^{\mathrm{on}},\ U^{\mathrm{off}},\ N^{\mathrm{st}}$ | minimum run time, minimum off time, maximum starts | `hp_min_on_h`, `hp_min_off_h`, `hp_max_starts` |
| $\overline{W},\ W^{0},\ \lambda$ | tank capacity, initial energy, loss per hour | `water_kwh`, `water_initial_kwh`, `water_loss_fraction` |
| $\alpha,\ \gamma,\ T^{0}$ | room retention, gain per thermal kWh, initial temperature | `room_retention`, `room_gain_c_per_kwh`, `room_initial_c` |
| $\overline{S},\ \underline{S},\ S^{0}$ | EV capacity, reserve, initial energy | `ev_capacity_kwh`, `ev_min_kwh`, `ev_initial_kwh` |
| $\overline{P}^{EV},\ \underline{P}^{EV},\ \eta^{EV}$ | wallbox maximum, minimum, charging efficiency | `ev_kw`, `ev_min_kw`, `ev_charge_eff` |

### Mathematical formulation of Part A

Continuous decision variables $g_t, e_t, v_t, h^{r}_t, h^{w}_t, c_t, d_t, q_t \ge 0$ for $t \in \mathcal{T}$ and states $B_t, W_t, T_t, S_t$ for $t = 0,\dots,24$.

$$
\min \sum_{t\in\mathcal{T}} \Big( p^{\mathrm{buy}}_t\, g_t - p^{\mathrm{sell}}_t\, e_t + c^{\mathrm{wear}} (c_t + d_t) \Big)\,\Delta t
\tag{A1}
$$

Electricity balance and power limits for all $t \in \mathcal{T}$:

$$
g_t - e_t + v_t + d_t = L_t + L^{\mathrm{app}}_t + h^{r}_t + h^{w}_t + c_t + q_t
\tag{A2}
$$

$$
g_t \le \overline{G},\quad e_t \le \overline{G},\quad v_t \le \Pi_t,\quad h^{r}_t + h^{w}_t \le \overline{P}^{HP},\quad c_t \le \overline{P}^{B},\quad d_t \le \overline{P}^{B},\quad q_t \le \overline{P}^{EV} a_t
\tag{A3}
$$

State transitions for all $t \in \mathcal{T}$ (battery lossless in Part A):

$$
B_{t+1} = B_t + (c_t - d_t)\,\Delta t
\tag{A4}
$$

$$
W_{t+1} = (1-\lambda)\, W_t + \mathrm{COP}^{w}_t\, h^{w}_t\, \Delta t - Q_t
\tag{A5}
$$

$$
T_{t+1} = \alpha\, T_t + (1-\alpha)\, \vartheta_t + \gamma\, \mathrm{COP}^{r}_t\, h^{r}_t\, \Delta t
\tag{A6}
$$

$$
S_{t+1} = S_t + \eta^{EV} q_t\, \Delta t - E_t
\tag{A7}
$$

State bounds, comfort band, initial and terminal states:

$$
0 \le B_t \le \overline{B},\qquad 0 \le W_t \le \overline{W},\qquad \underline{S} \le S_t \le \overline{S},\qquad \underline{T}_t \le T_{t+1} \le \overline{T}_t
\tag{A8}
$$

$$
B_0 = B^{0},\; W_0 = W^{0},\; T_0 = T^{0},\; S_0 = S^{0};\qquad B_{24} \ge B^{0},\; W_{24} \ge W^{0},\; T_{24} \ge T^{0},\; S_{24} \ge S^{0}
\tag{A9}
$$

In Part A, $L^{\mathrm{app}}_t$ is the fixed load of both appliances started at `default_start_h`.

*Notes*
Initial states come from `config.json`; every terminal state must be at least its initial value, so storage cannot be emptied for free. Trips are booked in the first away hour; charging is impossible while the car is away. In Part A both appliances run at `default_start_h` (a fixed load), blocking hours are ignored, and the heat pump may split an hour between room and tank.

## 3. Part B: MILP with operating rules

- **B1 heat pump.** Binary modes `y_r[t]`, `y_w[t]` with `y_r + y_w <= 1 - hp_blocked[t]` (one mode per hour; no operation during utility blocking hours). When a mode is on, its power lies between `hp_min_kw` and `hp_kw`. With `on = y_r + y_w`
```
and binary start/stop indicators `u/w`: ...,
```
`u + w <= 1`,
the heat pump is off before hour 0.
```
Minimum run time: ...,
minimum off time: ...,
```
at most `hp_max_starts` starts.
With total power `P = h_r + h_w`,
```
as well as ramping constraints: ...
and ...
```
- **B2 EV.** Binary `z[t] <= ev_home[t]` with `ev_min_kw*z <= q <= ev_kw*z` (a wallbox cannot charge below its minimum current).
- **B3 shiftable appliances.** For each appliance a binary start `x[a,s]` for every allowed start `earliest_start_h <= s <= latest_end_h - duration`; exactly one start per day. The appliance load in hour `t` is `sum_s x[a,s]*kw[a, t-s]`.
- **B4 battery.** Efficiencies `B[t+1] = B[t] + eta_c*c - d/eta_d` and a binary mode that forbids simultaneous charging and discharging.

### Mathematical formulation of Part B: building blocks and variants

Part B keeps (A1)–(A9) and adds binary variables. For most operating rules there are several correct formulations. Variants marked *equivalent* accept exactly the same integer solutions; they differ in model size and in how tight the LP relaxation is. Variants marked *stricter* forbid some plans that the other variants allow and can therefore change the optimum. Choose one variant per rule, state it in your formulation, and justify the choice.

Helper quantities: total heat-pump power $P_t = h^{r}_t + h^{w}_t$ and commitment $o_t \in \{0,1\}$ (heat pump on). Before the horizon the heat pump is off: $o_{-1} = 0$, $P_{-1} = 0$.

#### B1a Commitment and operating modes

*Variant M1 – one commitment binary* $y_t \in \{0,1\}$, $o_t = y_t$ (room and water may share an hour):

$$
\underline{P}^{HP} y_t \le h^{r}_t + h^{w}_t \le \overline{P}^{HP} y_t,\qquad y_t \le 1 - \beta_t
$$

*Variant M2 – one binary per mode* $y^{r}_t, y^{w}_t \in \{0,1\}$, $o_t = y^{r}_t + y^{w}_t$ (stricter than M1: one mode per hour):

$$
\underline{P}^{HP} y^{m}_t \le h^{m}_t \le \overline{P}^{HP} y^{m}_t \quad (m \in \{r, w\}),\qquad y^{r}_t + y^{w}_t \le 1 - \beta_t
$$

Blocking hours can alternatively be enforced without the binary by fixing the upper bounds of $h^{r}_t, h^{w}_t$ to zero whenever $\beta_t = 1$ (equivalent).

#### B1b Start and stop indicators

*Variant S1 – three binaries* $o_t, u_t, w_t$ (on, start, stop):

$$
o_t - o_{t-1} = u_t - w_t,\qquad u_t + w_t \le 1
$$

*Variant S2 – start and stop bounded separately* (equivalent):

$$
u_t \ge o_t - o_{t-1},\quad u_t \le o_t,\quad u_t \le 1 - o_{t-1},\qquad w_t \ge o_{t-1} - o_t,\quad w_t \le o_{t-1},\quad w_t \le 1 - o_t
$$

The upper bounds in S2 matter: without them a spurious $u_t = 1$ while the heat pump is already running would unlock the start-hour ramp allowance in R1.

Maximum number of starts (all variants):

$$
\sum_{t\in\mathcal{T}} u_t \le N^{\mathrm{st}}
$$

#### B1c Minimum run time and minimum off time

All three variants are equivalent for binary $o, u, w$; they are truncated at the horizon end.

*Variant U1 – turn-on/turn-off inequalities* (tightest LP relaxation):

$$
\sum_{s=\max(0,\,t-U^{\mathrm{on}}+1)}^{t} u_s \le o_t,\qquad
\sum_{s=\max(0,\,t-U^{\mathrm{off}}+1)}^{t} w_s \le 1 - o_t \qquad \forall t
$$

*Variant U2 – pairwise look-ahead*:

$$
u_t \le o_\tau \quad \forall \tau = t,\dots,\min(t+U^{\mathrm{on}}-1,\, 23),\qquad
w_t \le 1 - o_\tau \quad \forall \tau = t,\dots,\min(t+U^{\mathrm{off}}-1,\, 23)
$$

*Variant U3 – aggregated* (fewest constraints, weakest relaxation), with $\ell^{\mathrm{on}}_t = \min(U^{\mathrm{on}}, 24-t)$ and $\ell^{\mathrm{off}}_t = \min(U^{\mathrm{off}}, 24-t)$:

$$
\sum_{\tau=t}^{t+\ell^{\mathrm{on}}_t-1} o_\tau \ge \ell^{\mathrm{on}}_t\, u_t,\qquad
\sum_{\tau=t}^{t+\ell^{\mathrm{off}}_t-1} (1 - o_\tau) \ge \ell^{\mathrm{off}}_t\, w_t
$$

#### B1d Ramp limits

*Variant R1 – ramps with start and shutdown allowance*:

$$
P_t - P_{t-1} \le R\, o_{t-1} + P^{\mathrm{st}} u_t,\qquad
P_{t-1} - P_t \le R\, o_t + \overline{P}^{HP} w_t
$$

*Variant R2 – compact form with start and stop only* (equivalent to R1 for $P^{\mathrm{st}} \ge R$, slightly weaker LP relaxation):

$$
P_t - P_{t-1} \le R + (P^{\mathrm{st}} - R)\, u_t,\qquad
P_{t-1} - P_t \le R + (\overline{P}^{HP} - R)\, w_t
$$

*Variant R3 – symmetric ramp without binaries* (stricter: a start may not exceed $R$, and before a shutdown the power must first be ramped down to at most $R$):

$$
-R \le P_t - P_{t-1} \le R
$$

#### B2 EV charging

*Variant E1 – semi-continuous power*, $z_t \in \{0,1\}$:

$$
z_t \le a_t,\qquad \underline{P}^{EV} z_t \le q_t \le \overline{P}^{EV} z_t
$$

*Variant E2 – discrete charging levels* (stricter), levels $P_k \in \{4.2,\ 7.4,\ 11\}\,\mathrm{kW}$ and $z_{t,k} \in \{0,1\}$:

$$
q_t = \sum_{k} P_k\, z_{t,k},\qquad \sum_{k} z_{t,k} \le a_t
$$

#### B3 Shiftable appliances

*Variant X1 – start binaries*. Appliance $a$ has the profile $\kappa_{a,0},\dots,\kappa_{a,L_a-1}$ (`kw` per `step_h`), the earliest start $s^{\min}_a$ (`earliest_start_h`) and the exclusive end $s^{\mathrm{end}}_a$ (`latest_end_h`). With the allowed starts $\mathcal{S}_a = \{s^{\min}_a,\dots,s^{\mathrm{end}}_a - L_a\}$ and binaries $x_{a,s} \in \{0,1\}$:

$$
\sum_{s\in\mathcal{S}_a} x_{a,s} = 1,\qquad
L^{\mathrm{app}}_t = \sum_{a} \sum_{\substack{s\in\mathcal{S}_a\\ 0 \le t-s < L_a}} \kappa_{a,\,t-s}\; x_{a,s}
$$

*Variant X2 – running binaries with contiguity* (approximation: replaces the profile by its mean power $\bar\kappa_a$), $r_{a,t}, \sigma_{a,t} \in \{0,1\}$ and $r_{a,t} = 0$ outside the window:

$$
\sum_{t} r_{a,t} = L_a,\qquad \sigma_{a,t} \ge r_{a,t} - r_{a,t-1},\qquad \sum_{t} \sigma_{a,t} = 1,\qquad L^{\mathrm{app}}_t = \sum_{a} \bar\kappa_a\, r_{a,t}
$$

#### B4 Battery with losses

Replace (A4) by

$$
B_{t+1} = B_t + \Big(\eta^{c} c_t - \frac{d_t}{\eta^{d}}\Big)\Delta t
$$

*Variant BAT1 – mode binary* $m_t \in \{0,1\}$:

$$
c_t \le \overline{P}^{B} m_t,\qquad d_t \le \overline{P}^{B} (1 - m_t)
$$

*Variant BAT2 – no binary.* Keep only the efficiencies and check afterwards that $\min(c_t, d_t) = 0$ in every hour. Simultaneous charging and discharging only wastes energy and wear cost, so it does not pay as long as import is always more expensive than export; the LP relaxation shows whether the binary of BAT1 is binding.

*Optional – exclusive import and export*, $k_t \in \{0,1\}$: $g_t \le \overline{G} k_t$, $e_t \le \overline{G}(1 - k_t)$. This is not needed here because $p^{\mathrm{buy}}_t > p^{\mathrm{sell}}_t$ in every hour.

All variants above are acceptable. Each team picks one variant per rule, writes it down in its formulation, and implements it in `dsm_milp.py`; the public tests check the operating rules, not a specific formulation.

*Notes*
- Keep all Part A constraints.
- Report solver status and MIP gap.
- Solve the LP relaxation of your MILP (integrality dropped) as a lower bound.
- Minimum run and off times are truncated at the horizon end; initial-state obligations beyond "off before hour 0" are not modeled.

## Submission

- Submit reproducible code, the mathematical formulation of Parts A and B, the saved optimization inputs, and LP and MILP runtimes with status and MIP gap.
- Discuss what each operating rule represents physically.

## BONUS

The bonus part is optional. It goes beyond implementing the models and methods and covers analysis, validation and discussion.

### Analysis and validation

- For each day, compare the Part A LP, the MILP relaxation, and the MILP. Explain why the relaxation is a valid lower bound for the MILP but the Part A LP is not (fixed appliance starts versus technical rules).
- Which rule changes the cost most on which day?
- Plan with a flat tariff and evaluate that plan under the dynamic tariff. Vary the battery size, blocking hours, minimum run time, and EV minimum power.

### Bonus submission

- The comparison of LP, relaxation and MILP and one sensitivity experiment.
