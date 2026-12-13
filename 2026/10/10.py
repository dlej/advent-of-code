from dataclasses import dataclass
from math import prod
from pathlib import Path

from astar import AStar
from ortools.sat.python import cp_model

with open(Path(__file__).parent / "input", "r") as f:
    regions = f.read().strip()

test_regions = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
""".strip()
# regions = test_regions

regions = [r.splitlines() for r in regions.split("\n\n")]


@dataclass
class MazeGraph:
    vertices: list[tuple[int, int]]
    edges: set[tuple[tuple[int, int], tuple[int, int]]]
    starts: list[tuple[int, int]]
    ends: list[tuple[int, int]]

    def vertex_id_map(self):
        return {v: i for i, v in enumerate(self.vertices)}

    def neighborhood_map(self):
        nbhd = {v: set() for v in self.vertices}
        for u, v in self.edges:
            nbhd[u].add(v)
            nbhd[v].add(u)
        return nbhd


def rows_to_graph(rows):

    vertices = []
    edges = set()
    starts = []
    ends = []
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            if c != "#":
                vertices.append((i, j))
                for ii, jj in [(i - 1, j), (i, j + 1), (i + 1, j), (i, j - 1)]:
                    if rows[ii][jj] != "#":
                        edges.add(tuple(sorted(((i, j), (ii, jj)))))
            if c == "@":
                starts.append((i, j))
            elif c == "S":
                ends.append((i, j))

    return MazeGraph(vertices, edges, starts, ends)


def solve_maze_via_circuit(maze):

    model = cp_model.CpModel()

    graph = rows_to_graph(maze)
    vid_map = graph.vertex_id_map()

    arcs = []
    for u, v in graph.edges:
        x_uv = model.new_bool_var(f"arc{u}-{v}")
        x_vu = model.new_bool_var(f"arc{v}-{u}")
        e_uv = model.new_bool_var(f"edge{u}-{v}")
        model.add(e_uv == x_uv + x_vu)
        arcs.append((vid_map[u], vid_map[v], x_uv))
        arcs.append((vid_map[v], vid_map[u], x_vu))

    active_vertices = []
    for v in graph.vertices:
        x_v = model.new_bool_var(f"vertex{v}")
        active_vertices.append(x_v)
        arcs.append((vid_map[v], vid_map[v], ~x_v))

    arcs.append((vid_map[graph.ends[0]], vid_map[graph.starts[0]], True))

    model.add_circuit(arcs)
    obj = sum(active_vertices)
    model.minimize(obj)

    solver = cp_model.CpSolver()
    status = solver.solve(model)

    assert status == cp_model.CpSolverStatus.OPTIMAL
    return solver.value(obj) - 1


def mazes_from_region(region):
    dividers = [
        j for j in range(len(region[0])) if all(row[j] == "#" for row in region)
    ]
    mazes = [
        [row[j : dividers[k + 1] + 1] for row in region]
        for k, j in enumerate(dividers[:-1])
    ]
    return mazes


def solve_region(region):
    mazes = mazes_from_region(region)
    steps = [solve_maze_via_circuit(maze) for maze in mazes]
    return sum(steps)


print("Part 1:", prod(solve_region(r) for r in regions))


def flood_fill(region):

    shape = len(region), len(region[0])
    numel = prod(shape)

    model = cp_model.CpModel()
    vs = {}

    graph = rows_to_graph(region)
    for v in graph.vertices:
        name = f"v{v}"
        vs[name] = model.new_int_var(0, numel, name)

    for v in graph.ends:
        model.add(vs[f"v{v}"] == 0)

    for v, neighbors in graph.neighborhood_map().items():
        model.add_min_equality(
            vs[f"v{v}"] - 1, [vs[f"v{u}"] for u in neighbors]
        ).only_enforce_if(v not in graph.ends)

    solver = cp_model.CpSolver()
    status = solver.solve(model)

    assert status == cp_model.CpSolverStatus.OPTIMAL
    values = [solver.value(vs[f"v{v}"]) for v in graph.vertices]
    return values


class MultiMazeSolver(AStar):
    def __init__(self, region):
        super().__init__()
        self.graph = rows_to_graph(region)
        self.neighborhood_map = self.graph.neighborhood_map()
        self.vid_map = self.graph.vertex_id_map()
        self.flood_fill_values = flood_fill(region)

        dividers = [
            j for j in range(len(region[0])) if all(row[j] == "#" for row in region)
        ]
        start = []
        end = []
        for k, j in enumerate(dividers[:-1]):
            start.extend([v for v in self.graph.starts if j < v[1] < dividers[k + 1]])
            end.extend([v for v in self.graph.ends if j < v[1] < dividers[k + 1]])
        self.start = (tuple(start), 0)
        self.end = (tuple(end), None)

    def is_goal_reached(self, current, goal):
        return current[0] == goal[0]

    def heuristic_cost_estimate(self, n1, n2):
        """computes the 'direct' distance between two (x,y) tuples"""
        h = max(
            self.flood_fill_values[self.vid_map[u]]
            - self.flood_fill_values[self.vid_map[v]]
            for u, v in zip(n1[0], n2[0])
        )
        return h

    def distance_between(self, n1, n2):
        """this method always returns 1, as two 'neighbors' are always adjacent"""
        return 1

    def neighbors(self, node):
        """for a given coordinate in the maze, returns up to 4 adjacent(north,east,south,west)
        nodes that can be reached (=any adjacent coordinate that is not a wall)
        """
        neighbors = []
        for di, dj in [(-1, 0), (0, 1), (1, 0), (0, -1)]:
            cand = []
            for v in node[0]:
                i, j = v
                nb = (i + di, j + dj)
                if nb in self.neighborhood_map[v]:
                    cand.append(nb)
                else:
                    cand.append(v)
            if len(set(cand)) < len(cand):
                continue
            cand = tuple(cand)
            if cand == node[0]:
                continue
            neighbors.append((cand, node[1] + 1))

        return neighbors

    def astar(self, reversePath=False):
        return super().astar(self.start, self.end, reversePath)


def solve_region_multi(region):
    mms = MultiMazeSolver(region)
    res = list(mms.astar())
    return len(res) - 1


print("Part 2:", prod(solve_region_multi(r) for r in regions))
