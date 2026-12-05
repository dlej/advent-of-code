from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    barcodes = f.read().strip()

# test example

# barcodes = """
# rgbrgbrgbr
# ?rv
# o??v???y
# ??bg?v??
# ??b?????
# ???
# """.strip()

order = "roygbv"


def add_variables_to_model(model, i, barcode, min_len=1, max_len=20):
    max_len = min(len(barcode), max_len)
    vars = {}
    for j, c in enumerate(barcode):
        name = f"c{i},{j}"
        v = vars[name] = model.new_int_var(0, len(order) - 1, name)
        try:
            model.add(v == order.index(c))
        except ValueError:
            pass
    length_selectors = {}
    for l in range(min_len, max_len + 1):
        name = f"l{i}-{l}"
        length_selectors[name] = vars[name] = model.new_bool_var(name)
    model.add_exactly_one(length_selectors.values())
    name = f"len-{i}"
    v = vars[name] = model.new_int_var(min_len, max_len, name)
    model.add(v == sum(int(k.split("-")[-1]) * v for k, v in length_selectors.items()))

    for l in range(min_len, max_len + 1):
        for j in range(l):
            for k in range(j + l, len(barcode), l):
                model.add(vars[f"c{i},{j}"] == vars[f"c{i},{k}"]).only_enforce_if(
                    vars[f"l{i}-{l}"]
                )

    return vars


model = cp_model.CpModel()
variables = {}

for i, barcode in enumerate(barcodes.splitlines()):
    variables.update(add_variables_to_model(model, i, barcode))

s = sum(v for k, v in variables.items() if k.startswith("len-"))
model.minimize(s)

solver = cp_model.CpSolver()
status = solver.solve(model)

print(f"Part 1: {solver.value(s)}")

# test example

# barcodes = """
# rro??
# ?g
# ?g???
# ??r?????
# ??g?
# ??
# yy?v?o
# ???v
# b?g??
# ?y??v?or
# ????r?o
# ??
# ?????
# ?r??v?r
# """.strip()


min_len = 1
max_len = inc = 50
while True:
    model = cp_model.CpModel()
    variables = {}
    variables.update(
        add_variables_to_model(
            model, 0, "".join(barcodes.splitlines()), min_len=min_len, max_len=max_len
        )
    )

    s = variables["len-0"]
    model.minimize(s)

    solver = cp_model.CpSolver()
    status = solver.solve(model)

    if status == cp_model.CpSolverStatus.INFEASIBLE:
        print(".", end="", flush=True)
        min_len = max_len + 1
        max_len += inc
    else:
        print()
        break


print(f"Part 2: {solver.value(s)}")
