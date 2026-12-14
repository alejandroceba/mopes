"""Small LP/MILP builder for scipy.optimize.milp (solver HiGHS).

Variables are index arrays; a constraint is a list of (variable index, coefficient)
pairs with a lower and an upper bound. The objective is always minimized.
Examples: linear_model_cheatsheet.md.
"""
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix


class LinearModel:
    """Collects variables and constraints of  min c^T x  and solves the model with HiGHS."""

    def __init__(self):
        self.cost, self.lower, self.upper, self.integer = [], [], [], []
        self.rows, self.cols, self.values, self.lb, self.ub = [], [], [], [], []

    def variables(self, size, cost=0, lower=0, upper=np.inf, integer=0):
        """Add `size` variables and return their indices.

        cost, lower and upper are scalars or arrays of length `size`;
        integer=1 makes the variables integer (binary with upper=1).
        """
        start = len(self.cost)
        for target, value in ((self.cost, cost), (self.lower, lower),
                              (self.upper, upper), (self.integer, integer)):
            target.extend(np.broadcast_to(value, (size,)).tolist())
        return np.arange(start, start + size)

    def constraint(self, terms, lower=-np.inf, upper=np.inf):
        """Add  lower <= sum(coefficient * x[index] for index, coefficient in terms) <= upper.

        Use lower == upper for an equation.
        """
        row = len(self.lb)
        for col, value in terms:
            if value:
                self.rows.append(row); self.cols.append(int(col)); self.values.append(value)
        self.lb.append(lower); self.ub.append(upper)

    def solve(self, time_limit=60, gap=0):
        """Solve with HiGHS (time limit in seconds, relative MIP gap).

        Returns SciPy's result (x, fun, success, message, mip_gap) plus max_violation;
        raises RuntimeError if no feasible solution was found.
        """
        matrix = coo_matrix((self.values, (self.rows, self.cols)),
                            shape=(len(self.lb), len(self.cost))).tocsc()
        result = milp(np.array(self.cost), integrality=np.array(self.integer),
                      bounds=Bounds(self.lower, self.upper),
                      constraints=LinearConstraint(matrix, self.lb, self.ub),
                      options={"time_limit": time_limit, "mip_rel_gap": gap})
        if result.x is None:
            raise RuntimeError("No feasible solution: " + result.message)
        result.max_violation = float(max(0, np.max(np.array(self.lb) - matrix @ result.x),
                                        np.max(matrix @ result.x - np.array(self.ub)),
                                        np.max(np.array(self.lower)-result.x),
                                        np.max(result.x-np.array(self.upper))))
        return result
