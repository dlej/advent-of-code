from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    program = f.read().strip()

order = "roygbv"

# program = "roygbv"
# program = "vbgyor"
# program = "vvvvvv"

model = cp_model.CpModel()
variables = {"d0": model.new_constant(0)}

x = "r"
for i, y in enumerate(program):
    i += 1
    v = variables[f"d{i}"] = model.new_int_var(1, len(order), f"d{i}")
    model.add_modulo_equality(order.index(y), order.index(x) + v, len(order))
    x = y

s = sum(variables.values())

solver = cp_model.CpSolver()
status = solver.solve(model)

print(f"Part 1: {solver.value(s)}")

# program = "rybryb"
# program = "vrvbvg"
# program = "groovyyoyo"
# program = "roygbvroygbvroygbv"

model = cp_model.CpModel()
variables = {"d0": model.new_constant(0)}
for c in order:
    variables[f"n0{c}"] = model.new_constant(sum(x == c for x in program))
    variables[f"c0{c}"] = model.new_constant(1 if c == "r" else 0)


for i, y in enumerate(program):
    i += 1
    for c in order:
        variables[f"n{i}{c}"] = model.new_int_var(0, len(program), f"n{i}{c}")
        variables[f"c{i}{c}"] = model.new_int_var(0, 1, f"c{i}{c}")
        model.add(
            variables[f"n{i}{c}"] == variables[f"n{i - 1}{c}"] - variables[f"c{i}{c}"]
        )
    model.add_exactly_one(variables[f"c{i}{c}"] for c in order)
    v = variables[f"d{i}"] = model.new_int_var(0, len(order), f"d{i}")

    terms = []
    for c1 in order:
        for c2 in order:
            b = model.new_int_var(0, 1, f"c{i - 1}{c1}{i}{c2}")
            model.add_multiplication_equality(
                b, [variables[f"c{i - 1}{c1}"], variables[f"c{i}{c2}"]]
            )
            rhs = model.new_int_var(0, 2 * len(order), f"rhs{i - 1}{c1}{i}{c2}")
            model.add_multiplication_equality(rhs, [b, order.index(c1) + v])
            model.add_modulo_equality(b * order.index(c2), rhs, len(order))

s = sum(v for k, v in variables.items() if k.startswith("d"))
model.maximize(s)
status = solver.solve(model)


# for v in sorted(variables):
#     print(f"{v}: {solver.value(variables[v])}")
print(f"Part 2: {solver.value(s)}")
