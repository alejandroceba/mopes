# LinearModel cheat sheet

## Import

```python
import numpy as np
import pandas as pd
from linear_model import LinearModel   # student_templates/linear_model.py
```

## Data

```python
price = np.array([0.25]*7 + [0.40]*3 + [0.20]*6 + [0.45]*4 + [0.30]*4)   # EUR/kWh
pv = np.clip(3*np.sin(np.pi*(np.arange(24) - 6)/12), 0, None)              # kW
demand = np.full(24, 0.6)                                                   # kW
POWER = {"washer": 2.0, "dishwasher": 1.5}                                  # kW
```

## Sets and indices

```python
T = range(24)              # hours t = 0, ..., 23
S = range(len(T) + 1)      # states s = 0, ..., 24
DEVICES = list(POWER)      # devices d
n = len(T)
```

## Model initialization

```python
m = LinearModel()
```

## Continuous variables

```python
buy = m.variables(n, cost=price, upper=10)      # 0 <= buy[t] <= 10
sell = m.variables(n, cost=-0.08, upper=10)     # 0 <= sell[t] <= 10
pv_used = m.variables(n, upper=pv)              # 0 <= pv_used[t] <= pv[t]
charge = m.variables(n, upper=3)                # 0 <= charge[t] <= 3
discharge = m.variables(n, upper=3)             # 0 <= discharge[t] <= 3
soc = m.variables(n + 1, upper=8)               # 0 <= soc[s] <= 8
net = m.variables(n, lower=-np.inf)             # free variable
```

## Binary variables

```python
charging = m.variables(n, upper=1, integer=1)   # charging[t] in {0, 1}
```

## Integer variables

```python
modules = m.variables(1, cost=0.5, upper=4, integer=1)   # modules in {0, ..., 4}
```

## Variables per set element

```python
begin = {d: m.variables(n, upper=1, integer=1) for d in DEVICES}   # begin[d][t] in {0, 1}
```

## Objective

```python
# min  sum_t price[t]*buy[t] - 0.08*sell[t] + 0.5*modules   (set with cost=...)
m.cost[modules[0]] = 0.5                                     # change one coefficient
```

## Equality constraint

```python
m.constraint([(soc[0], 1)], lower=4, upper=4)                       # soc[0] = 4
```

## Inequality constraints

```python
m.constraint([(soc[n], 1)], lower=4)                                # soc[24] >= 4
for t in T:
    m.constraint([(charge[t], 1), (discharge[t], 1)], upper=3)      # charge[t] + discharge[t] <= 3
```

## Constraint for all t in T

```python
for t in T:
    load = [(begin[d][t], -POWER[d]) for d in DEVICES]
    m.constraint([(buy[t], 1), (sell[t], -1), (pv_used[t], 1),
                  (discharge[t], 1), (charge[t], -1)] + load,
                 lower=demand[t], upper=demand[t])
```

## State equation

```python
eta = 0.95
for t in T:
    m.constraint([(soc[t + 1], 1), (soc[t], -1),
                  (charge[t], -eta), (discharge[t], 1/eta)], 0, 0)  # soc[t+1] = soc[t] + eta*charge[t] - discharge[t]/eta
```

## Auxiliary variable

```python
for t in T:
    m.constraint([(net[t], 1), (buy[t], -1), (sell[t], 1)], 0, 0)    # net[t] = buy[t] - sell[t]
```

## Sum over a set

```python
for d in DEVICES:
    m.constraint([(begin[d][t], 1) for t in T], 1, 1)               # sum_t begin[d][t] = 1
```

## Time window

```python
for t in range(8):
    m.constraint([(begin["washer"][t], 1)], upper=0)                # no washer start before 8:00
```

## Big-M: continuous and binary

```python
for t in T:
    m.constraint([(charge[t], 1), (charging[t], -3)], upper=0)      # charge[t] <= 3*charging[t]
    m.constraint([(charge[t], 1), (charging[t], -1)], lower=0)      # charge[t] >= 1*charging[t]
    m.constraint([(discharge[t], 1), (charging[t], 3)], upper=3)    # discharge[t] <= 3*(1 - charging[t])
```

## Integer capacity

```python
for s in S:
    m.constraint([(soc[s], 1), (modules[0], -2)], upper=0)          # soc[s] <= 2*modules
```

## Solve

```python
r = m.solve()                            # LP or MILP (HiGHS)
r = m.solve(time_limit=60, gap=1e-6)     # time limit [s], relative MIP gap
```

## Results

```python
print(r.success, r.message)
print(r.fun)                             # objective value
print(r.x[buy])                          # all hours of one variable
print(r.x[soc[n]])                       # one value
print(r.mip_gap, r.max_violation)
print({d: int(np.argmax(r.x[begin[d]])) for d in DEVICES})
```

## Results as a table

```python
schedule = pd.DataFrame({"buy": r.x[buy], "sell": r.x[sell], "pv_used": r.x[pv_used],
                         "charge": r.x[charge], "discharge": r.x[discharge]})
print(schedule.round(2))
```

## LP relaxation

```python
m.integer = [0]*len(m.integer)
relaxed = m.solve()
print(round(relaxed.fun, 4), "<=", round(r.fun, 4))
```

## Infeasible model

```python
try:
    r = m.solve()
except RuntimeError as error:
    print(error)
```
