from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    instructions = f.read().strip()

# instructions = """
# A is at 10606,13707
# B is +17,-161 from A
# C is -91,+60 from D
# E is at 10379,13888
# G is +0,-0 from H
# SHOVEL is between F and C
# F is at 9960,13817
# D is between E and B
# """.strip()

model = cp_model.CpModel()
vs = {}

lb = -(2**31)
ub = 2**31 - 1

# Need to be able to consider fractional positions.
# Seems like only halves are required, but why not give
# them 256ths?
SCALE = 2**8

for instr in instructions.splitlines():
    for a in instr.split(" "):
        if not a.isalpha() or a in {"is", "at", "between", "and"}:
            continue
        name = f"{a}.x"
        vs[name] = model.new_int_var(lb, ub, name)
        name = f"{a}.y"
        vs[name] = model.new_int_var(lb, ub, name)
        name = f"{a}.relevant"
        vs[name] = model.new_bool_var(name)


for instr in instructions.splitlines():
    words = instr.split(" ")
    a = words[0]
    letters = [a]
    relevant = vs[f"{a}.relevant"]
    if words[2] == "at":
        x, y = [int(z) * SCALE for z in words[3].split(",")]
        model.add(vs[f"{a}.x"] == x).only_enforce_if(relevant)
        model.add(vs[f"{a}.y"] == y).only_enforce_if(relevant)
    elif words[2] == "between":
        b, c = words[3], words[5]
        if f"{b}.x" not in vs or f"{c}.x" not in vs:
            continue
        model.add(2 * vs[f"{a}.x"] == vs[f"{b}.x"] + vs[f"{c}.x"]).only_enforce_if(
            relevant
        )
        model.add(2 * vs[f"{a}.y"] == vs[f"{b}.y"] + vs[f"{c}.y"]).only_enforce_if(
            relevant
        )
        letters.extend([b, c])
    else:
        b = words[4]
        if f"{b}.x" not in vs:
            continue
        dx, dy = [int(z) * SCALE for z in words[2].split(",")]
        model.add(vs[f"{a}.x"] == vs[f"{b}.x"] + dx).only_enforce_if(relevant)
        model.add(vs[f"{a}.y"] == vs[f"{b}.y"] + dy).only_enforce_if(relevant)
        letters.append(b)

    rels = [vs[f"{w}.relevant"] for w in letters]
    if len(rels) == 1:
        model.add(rels[0] == True)
    else:
        for rel in rels[1:]:
            model.add(rels[0] == rel)


solver = cp_model.CpSolver()
status = solver.solve(model)

values = {k: solver.value(v) for k, v in vs.items()}
print(f"Part 1: {values['SHOVEL.x'] // SCALE},{values['SHOVEL.y'] // SCALE}")
print(f"Part 2: {values['X.x'] // SCALE},{values['X.y'] // SCALE}")
