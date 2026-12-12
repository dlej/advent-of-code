import heapq
import re
from pathlib import Path

from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    program = f.read().strip()

test_program = """
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
""".strip()
# program = test_program

program = program.splitlines()

model = cp_model.CpModel()
ub = 2**54
lb = -ub

vs = {"acc0": model.new_int_var(lb, ub, "acc0")}
v_pre = vs["acc0"]
for i, instr in enumerate(program):
    name = f"acc{i + 1}"
    v = vs[name] = model.new_int_var(lb, ub, name)
    if m := re.match(r"acc = acc \+ (-?\d+)", instr):
        a = int(m.group(1))
        res = model.add(v == v_pre + a)
    elif m := re.match(r"acc = (-?\d+) - acc", instr):
        a = int(m.group(1))
        res = model.add(v == a - v_pre)
    else:
        raise ValueError(f"cannot parse [{instr}]")

    name = f"cond{i + 1}"
    cond = vs[name] = model.new_bool_var(name)
    if m := re.search(r"if acc < (-?\d+)", instr):
        b = int(m.group(1))
        model.add(v_pre < b).only_enforce_if(cond)
        model.add(v_pre >= b).only_enforce_if(~cond)
    elif m := re.search(r"if acc > (-?\d+)", instr):
        b = int(m.group(1))
        model.add(v_pre > b).only_enforce_if(cond)
        model.add(v_pre <= b).only_enforce_if(~cond)
    else:
        model.add(cond == True)

    res.only_enforce_if(cond)
    model.add(v == v_pre).only_enforce_if(~cond)

    v_pre = v


init2026 = model.add(vs["acc0"] == 2026)

solver = cp_model.CpSolver()
status = solver.solve(model)

values = {k: solver.value(v) for k, v in vs.items()}
print("Part 1:", values[f"acc{i + 1}"])

inf = 10**100
intervals = [((-inf, inf), 1)]
for i, instr in enumerate(program):
    if m := re.match(r"acc = acc \+ (-?\d+)", instr):
        amt = int(m.group(1))
        op = lambda x: x + amt
    elif m := re.match(r"acc = (-?\d+) - acc", instr):
        amt = int(m.group(1))
        op = lambda x: amt - x
    else:
        raise ValueError(f"cannot parse [{instr}]")

    if m := re.search(r"if acc (<|>) (-?\d+)", instr):
        ltgt = m.group(1)
        t = int(m.group(2))
        for j, ((a, b), q) in enumerate(intervals[:]):
            if a <= t < b and ltgt == ">":
                intervals[j] = (a, t), q
                new_interval = tuple(sorted((op(t + 1), op(b))))
                intervals.append((new_interval, q))
            elif a < t <= b and ltgt == "<":
                intervals[j] = (t, b), q
                new_interval = tuple(sorted((op(a), op(t - 1))))
                intervals.append((new_interval, q))
            elif t < a and ltgt == ">" or b < t and ltgt == "<":
                intervals[j] = tuple(sorted((op(a), op(b)))), q

        assert all(a <= b for (a, b), q in intervals)

        heapq.heapify(intervals)
        new_intervals = []
        while len(intervals) > 1:
            (a, b), q = heapq.heappop(intervals)
            (na, nb), nq = heapq.heappop(intervals)
            if b < na:  # no overlap
                new_intervals.append(((a, b), q))
                heapq.heappush(intervals, ((na, nb), nq))
            elif a < na:  # overlap but first one has some non-overlapping on the left
                new_intervals.append(((a, na - 1), q))
                heapq.heappush(intervals, ((na, b), q))
                heapq.heappush(intervals, ((na, nb), nq))
            elif b < nb:  # both starting at a = na but first one ends before second
                heapq.heappush(intervals, ((a, b), q + nq))
                heapq.heappush(intervals, ((b + 1, nb), nq))
            else:  # both are exactly the same
                heapq.heappush(intervals, (((a, b), q + nq)))

        intervals = new_intervals + intervals

    else:
        intervals = sorted(
            (tuple(sorted((op(a), op(b)))), q) for ((a, b), q) in intervals
        )

print("Part 2:", next(q for (a, b), q in intervals if a <= 2026 <= b))
