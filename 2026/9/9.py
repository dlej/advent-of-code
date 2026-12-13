from math import isqrt
from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    board = f.read().strip()

test_board = """
...#..
......
F...F.
L..7..
......
...#..
""".strip()
test_board2 = """
F-7
|#|
L-J
""".strip()
test_board3 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""".strip()
# board = test_board3

board = board.splitlines()

tiles = ".#|-F7LJ"

model = cp_model.CpModel()
vs = {}

for i, row in enumerate(board):
    for j, c in enumerate(row):
        vts = []
        for t in tiles:
            name = f"tile{i},{j}={t}"
            vt = vs[name] = model.new_bool_var(name)
            vts.append(vt)
        model.add_exactly_one(vts)
        name = f"constrained{i},{j}"
        vc = vs[name] = model.new_bool_var(name)
        if c != ".":
            model.add(vts[tiles.index(c)] == True)
            model.add(vc == True)
        else:
            model.add(vts[tiles.index("#")] == False)
        model.add(~vc == vs[f"tile{i},{j}=."])

    for j in [-1, len(row)]:
        for t in tiles:
            name = f"tile{i},{j}={t}"
            vs[name] = model.new_constant(t == "#")
        name = f"constrained{i},{j}"
        vs[name] = model.new_constant(True)

for i in [-1, len(board)]:
    for j in range(-1, len(board[0]) + 1):
        for t in tiles:
            name = f"tile{i},{j}={t}"
            vs[name] = model.new_constant(t == "#")
        name = f"constrained{i},{j}"
        vs[name] = model.new_constant(True)

sides = ["top", "right", "bottom", "left"]
side_traces = ["|LJ", "-FL", "|F7", "-7J"]

for i in range(-1, len(board) + 1):
    for j in range(-1, len(board[0]) + 1):
        for side, st in zip(sides, side_traces):
            name = f"trace{i},{j}-{side}"
            v = vs[name] = model.new_bool_var(name)
            model.add_max_equality(v, [vs[f"tile{i},{j}={t}"] for t in st])
            name = f"constrained-trace{i},{j}-{side}"
            vc = vs[name] = model.new_bool_var(name)
            model.add_multiplication_equality(vc, [v, vs[f"constrained{i},{j}"]])
            name = f"constrained-notrace{i},{j}-{side}"
            vc = vs[name] = model.new_bool_var(name)
            model.add_multiplication_equality(vc, [~v, vs[f"constrained{i},{j}"]])


for i in range(len(board)):
    for j in range(len(board[0])):
        nb_ijs = [
            (i - 1, j, "bottom"),
            (i, j + 1, "left"),
            (i + 1, j, "top"),
            (i, j - 1, "right"),
        ]
        name = f"nb{i},{j}-trace"
        nb_trace = vs[name] = model.new_int_var(0, 4, name)
        model.add(
            nb_trace
            == sum(
                vs[f"constrained-trace{ii},{jj}-{side}"] for (ii, jj, side) in nb_ijs
            )
        )
        name = f"nb{i},{j}-trace-thresh"
        nb_trace_thresh = vs[name] = model.new_bool_var(name)
        model.add(nb_trace >= 2).only_enforce_if(nb_trace_thresh)
        model.add(nb_trace < 2).only_enforce_if(~nb_trace_thresh)

        name = f"nb{i},{j}-notrace"
        nb_notrace = vs[name] = model.new_int_var(0, 4, name)
        model.add(
            nb_notrace
            == sum(
                vs[f"constrained-notrace{ii},{jj}-{side}"] for (ii, jj, side) in nb_ijs
            )
        )
        name = f"nb{i},{j}-notrace-thresh"
        nb_notrace_thresh = vs[name] = model.new_bool_var(name)
        model.add(nb_notrace >= 2).only_enforce_if(nb_notrace_thresh)
        model.add(nb_notrace < 2).only_enforce_if(~nb_notrace_thresh)

        model.add_implication(nb_trace_thresh, vs[f"constrained{i},{j}"])
        model.add_implication(nb_notrace_thresh, vs[f"constrained{i},{j}"])

        for (ii, jj, os), s in zip(nb_ijs, sides):
            model.add(
                vs[f"trace{i},{j}-{s}"] == vs[f"trace{ii},{jj}-{os}"]
            ).only_enforce_if(vs[f"constrained{i},{j}"], vs[f"constrained{ii},{jj}"])

model.minimize(
    sum(
        vs[f"constrained{i},{j}"]
        for i, row in enumerate(board)
        for j in range(len(row))
    )
)

solver = cp_model.CpSolver()
status = solver.solve(model)

values = {k: solver.value(v) for k, v in vs.items()}

cost_map = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13, ".": 0, "#": 0}

rows = []
print_cost = 0
for i in range(-1, len(board) + 1):
    row = []
    for j in range(-1, len(board[0]) + 1):
        for t in tiles:
            if values[f"tile{i},{j}={t}"]:
                print_cost += cost_map[t] * (1 + i + 1000 * j)
                row.append(t)
    row = "".join(row)
    rows.append(row)
print_board = "\n".join(rows)
# print(print_board)
print("Part 1:", print_cost)


model.maximize(
    sum(
        vs[f"constrained{i},{j}"]
        for i, row in enumerate(board)
        for j in range(len(row))
    )
)

nonsolids = []
for i, row in enumerate(board):
    for j, c in enumerate(row):
        if c != "#":
            nonsolids.append((i, j))
nonsolid_idx_map = {x: i for i, x in enumerate(nonsolids)}

edges = set()
for i in range(len(board)):
    for j in range(len(board[0])):
        if (i, j) not in nonsolid_idx_map:
            continue
        k = nonsolid_idx_map[(i, j)]
        for nb, s, os in [
            ((i - 1, j), "top", "bottom"),
            ((i, j + 1), "right", "left"),
            ((i + 1, j), "bottom", "top"),
            ((i, j - 1), "left", "right"),
        ]:
            if nb not in nonsolid_idx_map:
                continue
            kk = nonsolid_idx_map[nb]
            ii, jj = nb
            k_, kk = sorted((k, kk))
            name = f"edge{k_}-{kk}"
            ve = vs[name] = model.new_bool_var(name)
            model.add_multiplication_equality(
                ve, [vs[f"trace{i},{j}-{s}"], vs[f"trace{ii},{jj}-{os}"]]
            )
            edges.add((k_, kk))

arcs = []
for k, kk in edges:
    i, j = nonsolids[k]
    ii, jj = nonsolids[kk]
    ii, jj = nb
    x_k_kk = model.new_bool_var(f"edge{k}->{kk}")
    x_kk_k = model.new_bool_var(f"edge{kk}->{k}")
    model.add(vs[f"edge{k}-{kk}"] == x_k_kk + x_kk_k)
    arcs.append((k, kk, x_k_kk))
    arcs.append((kk, k, x_kk_k))


model.add_circuit(arcs)

status = solver.solve(model)

values = {k: solver.value(v) for k, v in vs.items()}

rows = []
print_cost = 0
for i in range(-1, len(board) + 1):
    row = []
    for j in range(-1, len(board[0]) + 1):
        for t in tiles:
            if values[f"tile{i},{j}={t}"]:
                print_cost += cost_map[t] * (1 + i + 1000 * j)
                row.append(t)
    row = "".join(row)
    rows.append(row)
board = "\n".join(rows)
# print(board)
print("Part 2:", print_cost)
