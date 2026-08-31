import heapq
import copy

WALL = "#"
DANGER = "D"
FREE = "."
START = "S"
VICTIM = "V"

# Fixed 10x10 demo grid: a wall separates start (top-left) from the victim
# (top-right). The only crossing points are a 3-cell-wide danger tunnel at
# row 4 (short but risky) and the fully open bottom row (long but safe) -
# a genuine distance-vs-risk tradeoff for the `danger_multiplier` to resolve.
# At multiplier 1-4 the tunnel is cheaper; at 5+ the detour wins.
GRID_ROWS = [
    "S....###.V",
    ".....###..",
    ".....###..",
    ".....###..",
    ".....DDD..",
    ".....###..",
    ".....###..",
    ".....###..",
    ".....###..",
    "..........",
]
# normalize row lengths (pad shorter rows with free cells)
_max_len = max(len(r) for r in GRID_ROWS)
GRID_ROWS = [r.ljust(_max_len, FREE) for r in GRID_ROWS]

GRID = [list(row) for row in GRID_ROWS]
N_ROWS = len(GRID)
N_COLS = len(GRID[0])


def find_cell(symbol, grid=GRID):
    for r in range(N_ROWS):
        for c in range(N_COLS):
            if grid[r][c] == symbol:
                return (r, c)
    raise ValueError(f"Symbol {symbol} not found in grid")


START_POS = find_cell(START)
VICTIM_POS = find_cell(VICTIM)


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def cell_cost(pos, grid=GRID, danger_multiplier=5):
    r, c = pos
    cell = grid[r][c]
    if cell == DANGER:
        return danger_multiplier
    return 1


def neighbors(pos, grid=GRID):
    r, c = pos
    n_rows, n_cols = len(grid), len(grid[0])
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < n_rows and 0 <= nc < n_cols and grid[nr][nc] != WALL:
            yield (nr, nc)


def with_extra_walls(grid, cells):
    """Returns a deep-copied grid with the given (r, c) cells forced to WALL.

    Never overwrites a START or VICTIM marker cell.
    """
    new_grid = copy.deepcopy(grid)
    for (r, c) in cells:
        if new_grid[r][c] not in (START, VICTIM):
            new_grid[r][c] = WALL
    return new_grid


def run_astar(start=None, goal=None, grid=None, danger_multiplier=5):
    """Runs A* and returns (path, total_cost, expanded_order, steps).

    `danger_multiplier` scales the traversal cost of danger-zone cells,
    letting the caller trade distance against risk: a higher multiplier
    makes the agent route further out of its way to avoid danger zones
    (the "safest path" behavior), while 1 makes danger zones free to cross.

    steps: list of dicts, one per node expansion, each containing
    the set of nodes explored so far (for animation scrubbing).
    """
    grid = grid if grid is not None else GRID
    start = start if start is not None else START_POS
    goal = goal if goal is not None else VICTIM_POS

    counter = 0
    open_heap = [(manhattan(start, goal), counter, start, 0)]
    came_from = {}
    g_score = {start: 0}
    closed = set()
    expanded_order = []
    steps = []

    while open_heap:
        f, _, current, g = heapq.heappop(open_heap)
        if current in closed:
            continue
        closed.add(current)
        expanded_order.append(current)

        steps.append({
            "expanded": list(expanded_order),
            "current": current,
            "g": g,
            "h": manhattan(current, goal),
            "f": g + manhattan(current, goal),
        })

        if current == goal:
            break

        for nb in neighbors(current, grid):
            tentative_g = g + cell_cost(nb, grid, danger_multiplier)
            if tentative_g < g_score.get(nb, float("inf")):
                g_score[nb] = tentative_g
                came_from[nb] = current
                counter += 1
                heapq.heappush(open_heap, (tentative_g + manhattan(nb, goal), counter, nb, tentative_g))

    # reconstruct path
    path = []
    node = goal
    if goal in g_score:
        while node != start:
            path.append(node)
            node = came_from[node]
        path.append(start)
        path.reverse()

    total_cost = g_score.get(goal, None)
    return path, total_cost, expanded_order, steps


def path_cost(path, grid=None, danger_multiplier=5):
    """Sums traversal cost along an already-computed path (e.g. after
    stitching a traveled prefix to a replanned suffix)."""
    grid = grid if grid is not None else GRID
    if not path or len(path) < 2:
        return 0
    return sum(cell_cost(cell, grid, danger_multiplier) for cell in path[1:])
