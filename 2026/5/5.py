import re
from itertools import product
from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    buttons = f.read().strip().split(" ")

# buttons = "[9] [*9] [/2] [1->9] [oct] [bksp]".split(" ")


def press_button(display: int, button: str | None):
    if button is None:
        return display
    if (m := re.match(r"\[(\d+)\]", button)) is not None:
        A = int(m.group(1))
        return display * 10 + A
    if (m := re.match(r"\[\*(\d+)\]", button)) is not None:
        A = int(m.group(1))
        return display * A
    if (m := re.match(r"\[\/(\d+)\]", button)) is not None:
        A = int(m.group(1))
        return display // A
    if (m := re.match(r"\[(\d+)->(\d+)\]", button)) is not None:
        A = m.group(1)
        B = m.group(2)
        return int(str(display).replace(A, B))
    if button == "[oct]":
        return int(f"{display:o}")
    if button == "[bksp]":
        return display // 10


# print(press_button(123, None))
# print(press_button(0, "[3]"))
# print(press_button(3, "[3]"))
# print(press_button(0, "[*11]"))
# print(press_button(123, "[*11]"))
# print(press_button(118, "[/7]"))
# print(press_button(16, "[/7]"))
# print(press_button(101, "[1->8]"))
# print(press_button(0, "[0->8]"))
# print(press_button(123, "[oct]"))
# print(press_button(173, "[oct]"))
# print(press_button(26, "[bksp]"))
# print(press_button(2, "[bksp]"))
# print(press_button(0, "[bksp]"))


numbers = set()
for buttons_pressed in product(buttons + [None], repeat=3):
    display = 0
    for button in buttons_pressed:
        if button is not None:
            display = press_button(display, button)
    numbers.add(display)

print(f"Part 1: {sum(numbers)}")


model = cp_model.CpModel()
variables = {}

for display in range(10**4):
    name = f"d{display}"
    variables[name] = model.new_bool_var(name)

for display in range(10**4):
    name = f"d{display}"
    for button in buttons:
        new_name = f"d{press_button(display, button)}"
        if new_name not in variables:
            continue
        model.add(variables[new_name] == 1).only_enforce_if(variables[name])

model.add(variables["d0"] == 1)

s = sum(variables.values())
model.minimize(s)

solver = cp_model.CpSolver()
status = solver.solve(model)

reachable_sum = sum(int(k[1:]) * solver.value(v) for k, v in variables.items())
print(f"Part 2: {reachable_sum}")
