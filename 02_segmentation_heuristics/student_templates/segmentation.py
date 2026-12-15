def greedy_medoids(distance, k):
    """Part A: construction heuristic (PAM BUILD) on an n×n distance matrix.
    Return k distinct customer indices; deterministic (ties: lowest index).
    """
    raise NotImplementedError("Select medoids greedily")


def regret_assignment(distance, medoids, capacity=None):
    """Part A: greedy capacitated assignment by largest regret.
    capacity defaults to n/k. Each medoid stays in its own group.
    Return labels (length n, group index = position in medoids), cost.
    """
    raise NotImplementedError("Assign customers by regret")


def improve_segments(distance, medoids, labels, max_rounds=100):
    """Part A: local search with pairwise customer exchanges and medoid updates.
    Group sizes must not change. Return dict medoids, labels, objective, trace
    (objective after each improvement, never increasing), swaps, rounds.
    """
    raise NotImplementedError("Improve the segmentation locally")


def balanced_assignment(distance, medoids):
    """Part B: exact equal-size assignment for fixed medoids.
    Each medoid stays in its own group (labels[medoids[g]] == g); the other customers
    fill the remaining places. Return labels (length n), cost.
    """
    raise NotImplementedError("Solve capacitated assignment exactly")


def metaheuristic(features, k=4, iterations=300, seed=42, initial=None):
    """Part B: a metaheuristic of your choice (e.g. simulated annealing, tabu search,
    genetic algorithm, iterated local search, variable neighborhood search).

    features: n×m array; k teams of exactly n/k customers; iterations: search budget;
    seed: makes the run reproducible; initial: optional k start medoids.
    Return dict: medoids (k distinct customer indices, each in its own team),
    labels (length n), objective (sum of squared distances to the team medoid),
    seed, trace. trace rows: iteration, current objective, best objective
    (further columns allowed). Return the best visited solution, not the last one.
    """
    raise NotImplementedError("Implement your metaheuristic")
