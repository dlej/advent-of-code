from itertools import combinations
from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    connections = f.read().strip()

# connections = """
# 7-8
# 6-9,8
# 1-4,6
# 5-7,6,2
# 9-2,4
# 3-1
# 8-3
# """.strip()

graph = {}
for line in connections.splitlines():
    a, bs = line.split("-")
    a = int(a)
    for b in bs.split(","):
        b = int(b)
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)

ne = sum(len(e) for e in graph.values()) // 2
grid_size = 0
while 2 * grid_size * (grid_size - 1) < ne:
    grid_size += 1

model = cp_model.CpModel()
vs = {}

for a, e in graph.items():
    name = f"x{a}"
    v = vs[name] = model.new_int_var(1, grid_size, name)
    if len(e) == 2:
        model.add(v == 1)

for a, e in graph.items():
    if len(e) == 2:
        continue
    name = f"m{a}"
    v = vs[name] = model.new_int_var(1, grid_size, name)
    model.add_min_equality(v, [vs[f"x{b}"] for b in e])
    model.add(vs[f"x{a}"] == v + 1)

solver = cp_model.CpSolver()
status = solver.solve(model)

values = {k: solver.value(v) for k, v in vs.items()}
print("Part 1:", max(values.items(), key=lambda kv: kv[1])[0][1:])


model = cp_model.CpModel()
vs = {}

# coordinates = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
coordinates = {1: (47, 30), 2: (29, 59), 3: (56, 35)}

minx = min(x[0] for x in coordinates.values())
maxx = max(x[0] for x in coordinates.values())
miny = min(x[1] for x in coordinates.values())
maxy = max(x[1] for x in coordinates.values())

for a, e in graph.items():
    name = f"x{a}"
    vx = vs[name] = model.new_int_var(minx - grid_size, maxx + grid_size, name)
    name = f"y{a}"
    vy = vs[name] = model.new_int_var(miny - grid_size, maxy + grid_size, name)
    if a in coordinates:
        x, y = coordinates[a]
        model.add(vx == x)
        model.add(vy == y)

for a, e in graph.items():
    if len(e) == 4:
        conditions = []
        for e1, e2 in combinations(e, 2):
            e3, e4 = [b for b in e if b != e1 and b != e2]
            name = f"mx{a}:{e1}-{e2}"
            v = vs[name] = model.new_bool_var(name)
            model.add(
                vs[f"x{e1}"] - vs[f"x{a}"] == vs[f"x{a}"] - vs[f"x{e2}"]
            ).only_enforce_if(v)
            model.add_abs_equality(1, vs[f"x{e1}"] - vs[f"x{a}"]).only_enforce_if(v)
            model.add(vs[f"y{e1}"] == vs[f"y{a}"]).only_enforce_if(v)
            model.add(vs[f"y{e2}"] == vs[f"y{a}"]).only_enforce_if(v)
            model.add(
                vs[f"y{e3}"] - vs[f"y{a}"] == vs[f"y{a}"] - vs[f"y{e4}"]
            ).only_enforce_if(v)
            model.add_abs_equality(1, vs[f"y{e3}"] - vs[f"y{a}"]).only_enforce_if(v)
            model.add(vs[f"x{e3}"] == vs[f"x{a}"]).only_enforce_if(v)
            model.add(vs[f"x{e4}"] == vs[f"x{a}"]).only_enforce_if(v)
            conditions.append(v)
        model.add_exactly_one(conditions)
    if len(e) == 3:
        conditions = []
        for e1, e2 in combinations(e, 2):
            name = f"mx{a}:{e1}-{e2}"
            v = vs[name] = model.new_bool_var(name)
            model.add(
                vs[f"x{e1}"] - vs[f"x{a}"] == vs[f"x{a}"] - vs[f"x{e2}"]
            ).only_enforce_if(v)
            model.add_abs_equality(1, vs[f"x{e1}"] - vs[f"x{a}"]).only_enforce_if(v)
            model.add(vs[f"y{e1}"] == vs[f"y{a}"]).only_enforce_if(v)
            model.add(vs[f"y{e2}"] == vs[f"y{a}"]).only_enforce_if(v)
            conditions.append(v)
            name = f"my{a}:{e1}-{e2}"
            v = vs[name] = model.new_bool_var(name)
            model.add(
                vs[f"y{e1}"] - vs[f"y{a}"] == vs[f"y{a}"] - vs[f"y{e2}"]
            ).only_enforce_if(v)
            model.add_abs_equality(1, vs[f"y{e1}"] - vs[f"y{a}"]).only_enforce_if(v)
            model.add(vs[f"x{e1}"] == vs[f"x{a}"]).only_enforce_if(v)
            model.add(vs[f"x{e2}"] == vs[f"x{a}"]).only_enforce_if(v)
            conditions.append(v)
        model.add_exactly_one(conditions)

solver = cp_model.CpSolver()
status = solver.solve(model)

values = {k: solver.value(v) for k, v in vs.items()}
print(f"Part 2: {values['x2026']},{values['y2026']}")
