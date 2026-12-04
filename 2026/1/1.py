import math
from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    vals = [int(x) for x in f]

model = cp_model.CpModel()
variables = {}

terms = []
for i, v in enumerate(vals):
    if v not in variables:
        x = model.new_int_var(0, 1, f"x={v}")
        variables[v] = x
    else:
        x = variables[v]
    terms.append(x)

s = sum(terms)
n = sum(variables.values())

model.add(n == 3)
model.maximize(s)

solver = cp_model.CpSolver()
status = solver.solve(model)

p = math.prod(v for v, x in variables.items() if solver.value(x) > 0)
print(f"Part 1: {p}")

model.minimize(s)
status = solver.solve(model)

p = math.prod(v for v, x in variables.items() if solver.value(x) > 0)
print(f"Part 2: {p}")
