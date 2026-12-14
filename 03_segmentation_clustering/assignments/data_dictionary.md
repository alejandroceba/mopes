# Data dictionary

| File/field | Meaning |
| --- | --- |
| `load_profiles.csv` | 161,280 rows: 120 customers × 4 seasons × 14 days × 24 hours |
| `customer_id` | C000–C119, identifier |
| `timestamp` | 14 days each starting on 1 January, 1 April, 1 July, and 1 October 2024; hourly, no daylight-saving transitions |
| `load_kw` | raw synthetic meter reading, kW (hourly mean); contains missing values, two-day outages, a few negative readings, and isolated spikes |
| `config.json` | `teams=5`, `customers_per_team=24`, `k_range=[2, 8]` for the cluster analysis; metaheuristic iteration budget FAST 150 and FULL 1,000 per seed; seeds 42/43/44 |

The simulation contains households, heat-pump households, night-charging EV customers, customers with night storage heating, and small commercial customers, with individual scales, time shifts, opening hours and noise. Types overlap (some households charge an EV at night). The natural groups have unequal sizes, so the equal-team rule is restrictive. Type labels are available only to instructors and must not be used.
