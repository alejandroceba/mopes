# Exercise 3: Customer segmentation from raw meter data with clustering

## Context and learning objective

The retailer of exercise 2 now has a larger portfolio: 120 customers with raw hourly smart-meter readings, to be served by five teams of exactly 24 customers. This time no features are given. You clean the data, design features, explore the natural group structure with unsupervised learning, and then apply your capacity-constrained methods from exercise 2.

Learning objectives: data cleaning, feature engineering, K-Means and hierarchical (agglomerative) clustering, choice of the number of clusters, and the difference between natural clusters and an operational capacity rule.

The files are in `data/`; parameters are in `config.json`. Reuse your `segmentation.py` from exercise 2; the public tests are the same. The method guides of exercise 2 are included again: `assignments/part_a_heuristic.md` (construction heuristic and local search) and `assignments/metaheuristics.md` (flow charts of common metaheuristics).

## 1. Inspect and clean the raw data

The readings cover 14 days in each of four seasons. Check duplicates, the time axis per customer, missing values, physically impossible values, and isolated spikes. Define and justify a cleaning rule; it must not flatten genuine load blocks such as night storage heating or night-time EV charging. Fill gaps within each customer's series and report how many values you changed and why.

## 2. Design features

Start with the mean daily shape normalized by the mean load (as in exercise 2). Design at least one alternative, for example seasonal shapes (4×24 values), weekday/weekend shapes, or consumption volume. Explain what each feature set makes similar: shape versus volume, season versus time of day.

## 3. Cluster without capacities

Compare K-Means, Ward linkage, and average linkage for `k` in the range of `config.json`. Report inertia (elbow), silhouette scores and cluster sizes; draw a Ward dendrogram. Agglomerative clustering is hierarchical, not an independent alternative. Choose a feature set and a plausible number of clusters and justify the choice with these criteria only; no labels are available.

## 4. Apply the capacity rule

The natural clusters have unequal sizes. Assign the customers to five teams of 24 with your methods from exercise 2: construction heuristic, local search, and your metaheuristic. Use the clustering result as an informed start: take the most central customer of each cluster as a start medoid. Compare objective, runtime, and the agreement between capacity-constrained teams and natural clusters (adjusted Rand index between your two labelings).

## Submission

Submit reproducible code, a cleaning report, the feature definitions, clustering metrics with plots, the team assignments, and runtimes. Discuss data quality, model choice, and the effect of the capacity rule separately.

## BONUS

The bonus part is optional. It goes beyond implementing the models and methods and covers analysis, validation and discussion.

### Analysis and validation

Repeat the checks of exercise 2 for every solution. Analyze how the cleaning rule, the feature set and the start solution change the result.
- Which customers are moved out of their natural cluster by the capacity rule, and are those moves plausible?
- Optional: test cluster stability across the four measurement blocks or replace equal sizes by bounds.

### Bonus submission

- The independent checks and one sensitivity experiment.
