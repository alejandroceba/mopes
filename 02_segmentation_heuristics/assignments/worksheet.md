# Exercise 2: Capacity-constrained customer segmentation with a heuristic and a metaheuristic

## Context and learning objective

An energy retailer assigns 96 customers to four service teams of exactly 24 customers each. Each team is represented by an actual customer, its medoid. Customers with similar load shapes should share a team. The problem is combinatorial: there are far too many assignments to enumerate.

This exercise uses **given features**: `profile_features.csv` contains each customer's mean daily load shape (24 hourly values, normalized by the customer's mean load). Exercise 3 repeats the task from raw meter data with your own features and clustering methods and reuses your code.

- **Part A:** construction heuristic and local search.
- **Part B:** a metaheuristic of your choice.

The files are in `data/`; parameters are in `config.json`. The template is `student_templates/segmentation.py`. Formulas and figures for Part A are in `assignments/part_a_heuristic.md`; flow charts of common metaheuristics for Part B are in `assignments/metaheuristics.md`.

## 1. Inspect the features and formulate the problem

Plot several shapes and check that each row has mean 1. Compute the squared Euclidean distance matrix `d`. Select four distinct medoids and assign every customer to exactly one team with exactly 24 customers per team. Minimize `sum_i d[i, medoid(team(i))]`. Equal team sizes are an operational capacity rule, not a property of the customers.

## 2. Part A: construction heuristic and local search

1. **Medoids (PAM BUILD).** Choose the customer with the smallest total distance to all others. Then repeatedly add the customer that most reduces `sum_i min_m d[i, m]` (capacities ignored). Break ties by the lowest index.
2. **Regret assignment.** Fix each medoid to its own team. Repeatedly pick the unassigned customer with the largest regret, the cost difference between its best and second-best team that still has free capacity, and assign it to its best open team. Explain why "largest regret first" beats "nearest team in index order".
3. **Local search.** Exchange two non-medoid customers of different teams whenever this lowers the objective, until no improving exchange exists. Then move each medoid to the most central member of its team. Repeat both steps until nothing changes. Team sizes never change.

Record the objective after every improvement. For the medoids from step 1, compare the regret assignment with the exact assignment (see Part B) to quantify the gap of the greedy step.

## 3. Part B: metaheuristic of your choice

Improve the segmentation with a **metaheuristic of your choice**, for example simulated annealing, tabu search, a genetic algorithm, iterated local search, or variable neighborhood search. Justify your choice.

Whatever you choose, define:

- **Solution representation:** for example the four medoids, or the team label of every customer.
- **Neighborhood or variation operators:** for example swapping a medoid with a non-medoid, exchanging two customers of different teams, or recombining two solutions.
- **Feasibility:** every solution has exactly 24 customers per team; keep moves feasible or repair them.
- **Escaping local optima:** how the method accepts worse solutions or diversifies (temperature, tabu list, population, perturbation).
- **Stopping rule:** an iteration budget from `config.json` (`fast_iterations`, `full_iterations`).

Track the current and the best solution separately and return the best one; record the best objective per iteration. Use a seed so that runs are reproducible. A useful building block: for fixed medoids, the equal-size assignment can be solved exactly with `scipy.optimize.linear_sum_assignment`. Keep every medoid in its own team and assign the other 92 customers to 23 slots per medoid. Repeating each medoid as 24 slots for all 96 customers is not enough: squared distances violate the triangle inequality, so the solver may move a medoid into another team. Compare random starts with the Part A start for at least three seeds. Implement the method as `metaheuristic` in `student_templates/segmentation.py`.

## Submission

Submit reproducible code, pseudocode of both parts with the justification of your metaheuristic, the saved input, the team assignments, runtimes, and the traces. Discuss solution quality, runtime, and the effect of the capacity rule.

## BONUS

The bonus part is optional. It goes beyond implementing the models and methods and covers analysis, validation and discussion.

### Analysis and validation

Check every solution independently: each customer appears exactly once, every team has 24 customers, the medoids are distinct customers in their own teams, and the objective is recomputed from the labels. Compare objective and runtime of construction, local search, and your metaheuristic over several seeds and starts.
- Why does local search stop in a local optimum, and how does your metaheuristic escape it?
- Why does the metaheuristic give no optimality guarantee? Vary its iteration budget and its parameters (for example temperature and cooling, tabu tenure, or population size).
- Optional: replace equal sizes by lower and upper bounds; which parts of your heuristic must change, and why does the Hungarian algorithm no longer apply directly?

### Bonus submission

- The independent checks and the comparison over seeds, starts and parameters.
