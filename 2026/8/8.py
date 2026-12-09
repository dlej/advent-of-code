from math import isqrt
from itertools import combinations
from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    parameters = f.read().strip()

# parameters = """
# Seed: abcde
# Password start: 60
# Password length: 8
# """.strip()

parameters = parameters.splitlines()
seed = parameters[0].split(" ")[-1]
password_start = int(parameters[1].split(" ")[-1])
password_length = int(parameters[2].split(" ")[-1])

l = len(seed)


def get_source_index(i):
    # for n @ start of step k:
    # n - 1 = l + 0 + 1 + 2 + ... + k - 1
    #       = l + k * (k - 1) / 2
    k = (isqrt(8 * (i - l) - 7) + 1) // 2
    n = l + k * (k - 1) // 2 + 1
    return k + k - 1 + n - i


def get_password(start):

    model = cp_model.CpModel()
    vs = {}

    for i, _ in enumerate(seed):
        name = f"x{i + 1}"
        v = vs[name] = model.new_int_var(0, l - 1, name)
        model.add(v == i)

    queue = list(range(start, start + password_length))
    while len(queue) > 0:
        i = queue.pop(0)
        name = f"x{i}"
        if name not in vs:
            vs[name] = model.new_int_var(0, l - 1, name)
        j = get_source_index(i)
        source_name = f"x{j}"
        if source_name not in vs:
            vs[source_name] = model.new_int_var(0, l - 1, source_name)
            queue.append(j)
        model.add(vs[name] == vs[source_name])

    solver = cp_model.CpSolver()
    status = solver.solve(model)

    values = {k: solver.value(v) for k, v in vs.items()}
    password = "".join(
        seed[values[f"x{i}"]] for i in range(start, start + password_length)
    )

    return password


password = get_password(password_start)
print("Part 1:", password)


## Part 2
password = get_password(password_start + 100000000000000)
print("Part 2:", password)
