import functools
import heapq
import operator
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import parsy

with open(Path(__file__).parent / "input", "r") as f:
    raw_schematic = f.read().strip()

test_raw_schematic = """
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
""".strip()
# raw_schematic = test_raw_schematic

header = (
    parsy.string('Room "')
    >> (parsy.letter | parsy.digit)
    << parsy.string('":')
    << parsy.whitespace
)
recursive_row = (parsy.letter | parsy.digit).many().concat() << parsy.whitespace
mundane_row = parsy.regex(r"[\.#]+") << parsy.whitespace.many()
parser = parsy.seq(header, recursive_row.many(), mundane_row.many()).many()


@dataclass
class Schematic:
    recur: list[str]
    mundane: list[str]

    def shape(self):
        return len(self.recur), len(self.recur[0])


schematic: dict[str, Schematic] = {}
for name, recur, mundane in parser.parse(raw_schematic):
    schematic[name] = Schematic(recur, mundane)

shape = next(iter(schematic.values())).shape()
assert (
    all(schem.shape() == shape for schem in schematic.values()) and shape[0] == shape[1]
)


@dataclass
class Graph:
    edges: list[tuple[frozenset[str, str], int]]
    vertices: list[str] = None
    neighbor_map: dict[str, list[tuple[str, int]]] = None
    vertex_id_map: dict[str, int] = None

    def __post_init__(self):
        self.vertices = sorted(
            set(functools.reduce(operator.iadd, (list(e) for e, _ in self.edges), []))
        )
        self.neighbor_map = {v: [] for v in self.vertices}
        for (u, v), c in self.edges:
            self.neighbor_map[u].append((v, c))
            self.neighbor_map[v].append((u, c))
        self.vertex_id_map = {v: i for i, v in enumerate(self.vertices)}

    def rename_vertices(self, fun):
        return type(self)(
            [(frozenset(fun(u), fun(v)), c) for ((u, v), c) in self.edges]
        )

    def __contains__(self, obj):
        return obj in self.neighbor_map


def prepend_minor(s, minor):
    major, *minors = s.split(".")
    return ".".join([major, str(minor), *minors])


@dataclass
class RoundState:
    depth: int
    graphs: dict[str, Graph]


inf = float("inf")


def bfs(graph: Graph, a: str):
    best = {a: 0}
    q = [(0, a)]
    while q:
        c, u = heapq.heappop(q)
        for v, w in graph.neighbor_map[u]:
            w += c
            if w < best.setdefault(v, inf):
                best[v] = w
                heapq.heappush(q, (w, v))
    return best


def do_round(state: RoundState):
    new_state = RoundState(state.depth + 1, {})

    for name, schem in schematic.items():
        if state.depth == 0:
            room = schem.mundane
        else:
            room = schem.recur

        end_points = []

        internal_edges: set[frozenset[str, str], int] = set()

        for i, row in enumerate(room):
            for j, c in enumerate(row):
                g = state.graphs[c]
                if i == 0 and "U" in g:
                    end_points.append(f"{i},{j}-U")
                elif j == len(row) - 1 and "R" in g:
                    end_points.append(f"{i},{j}-R")
                elif i == len(room) - 1 and "D" in g:
                    end_points.append(f"{i},{j}-D")
                elif j == 0 and "L" in g:
                    end_points.append(f"{i},{j}-L")

                for (u, v), w in g.edges:
                    internal_edges.add((frozenset((f"{i},{j}-{u}", f"{i},{j}-{v}")), w))

                for ii, jj, s, ss in [
                    (i - 1, j, "U", "D"),
                    (i, j + 1, "R", "L"),
                    (i + 1, j, "D", "U"),
                    (i, j - 1, "L", "R"),
                ]:
                    if not (0 <= ii < len(room) and 0 <= jj < len(row)):
                        continue
                    cc = room[ii][jj]
                    gg = state.graphs[cc]
                    if s in g and ss in gg:
                        internal_edges.add(
                            (frozenset((f"{i},{j}-{s}", f"{ii},{jj}-{ss}")), 0)
                        )

        edges = set()
        g = Graph(list(internal_edges))
        for u in end_points:
            sol = bfs(g, u)
            for v in end_points:
                if v in sol and (c := sol[v]) > 0:
                    assert {u, v}.issubset(
                        {
                            f"0,{shape[1] // 2}-U",
                            f"{shape[0] // 2},{shape[1] - 1}-R",
                            f"{shape[0] - 1},{shape[1] // 2}-D",
                            f"{shape[0] // 2},0-L",
                        },
                    )
                    edges.add((frozenset((u[-1], v[-1])), c))

        new_state.graphs[name] = Graph(list(edges))

    return new_state


round_state = RoundState(
    0,
    {
        ".": Graph([(frozenset((d1, d2)), 1) for d1, d2 in combinations("URDL", 2)]),
        "#": Graph([]),
    },
)

for _ in range(8 + 2):
    round_state = do_round(round_state)

print("Part 1:", round_state.graphs["T"].neighbor_map["L"][0][1] - 1)
