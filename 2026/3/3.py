from itertools import combinations
from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    tree_map = f.read().strip()

# tree_map = """
# #####
# #####
# #####
# #####
# #####
# """.strip()

tree_map = tree_map.splitlines()

trees = []
for i, row in enumerate(tree_map):
    for j, c in enumerate(row):
        if c == "#":
            trees.append((i, j))


def build_square_model(rotated=False):

    model = cp_model.CpModel()
    variables = {}

    pairs_by_shape = {}
    for (k, (i, j)), (kk, (ii, jj)) in combinations(enumerate(trees), 2):
        if jj < j or jj == j and ii < i:
            i, ii = ii, i
            j, jj = jj, j
        if kk < k:
            k, kk = kk, k
        pairs_by_shape.setdefault((ii - i, jj - j), set()).add((k, kk))

    seen_shapes = set()
    for shape, pairs in pairs_by_shape.items():
        di, dj = shape
        if not rotated and di * dj != 0:
            continue

        if di > 0:
            shape2 = -dj, di
        else:
            shape2 = dj, -di

        canonical = tuple(sorted([shape, shape2]))
        if canonical in seen_shapes:
            continue
        seen_shapes.add(canonical)

        try:
            pairs2 = pairs_by_shape[shape2]
        except KeyError:
            continue
        tree_set = {k for pair in pairs | pairs2 for k in pair}
        # iterate a bit to prune out trees that don't have complementary pairs
        for _ in range(10):
            tree_set &= {k for pair in pairs for k in pair}
            tree_set &= {k for pair in pairs2 for k in pair}
            pairs = {p for p in pairs if tree_set.issuperset(p)}
            pairs2 = {p for p in pairs2 if tree_set.issuperset(p)}
        all_pairs = pairs | pairs2

        for quad in combinations(sorted(tree_set), 4):
            quad = tuple(sorted(quad))
            sides = []
            for pair in combinations(quad, 2):
                pair = tuple(sorted(pair))
                name = f"side{pair}"
                v = variables[name] = model.new_constant(1 if pair in all_pairs else 0)
                sides.append(v)
            name = f"shape{canonical}quad_count{quad}"
            c = variables[name] = model.new_int_var(0, 6, name)
            model.add(c == sum(sides))
            name = f"shape{canonical}square{quad}"
            v = variables[name] = model.new_bool_var(name)
            model.add(c >= 4).only_enforce_if(v)
            model.add(c < 4).only_enforce_if(~v)

    return model, variables


model, variables = build_square_model(False)
s = sum(v for k, v in variables.items() if "square" in k)

solver = cp_model.CpSolver()
status = solver.solve(model)

print(f"Part 1: {solver.value(s)}")


model, variables = build_square_model(True)
s = sum(v for k, v in variables.items() if "square" in k)

status = solver.solve(model)

print(f"Part 2: {solver.value(s)}")
