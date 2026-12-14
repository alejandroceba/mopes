# Data dictionary

| File/field | Meaning |
| --- | --- |
| `profile_features.csv` | 96 rows, one per customer |
| `customer_id` | C000–C095, identifier |
| `h00` … `h23` | mean load in this hour of the day divided by the customer's mean load (dimensionless; each row has mean 1) |
| `config.json` | `teams=4`, `customers_per_team=24`; metaheuristic iteration budget FAST 150 and FULL 1,000 per seed; seeds 42/43/44 |
