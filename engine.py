import random
import heapq
from collections import deque

# Building configuration
CELL = 28
COLS = 25
ROWS = 18

# Emergency exits
EXITS = [(0, 8), (24, 9), (12, 0)]


def make_building():
    walls = set()

    for x in range(COLS):
        walls.add((x, 0))
        walls.add((x, ROWS - 1))

    for y in range(ROWS):
        walls.add((0, y))
        walls.add((COLS - 1, y))

    for exit_pos in EXITS:
        walls.discard(exit_pos)

    obstacles = [
        (5, 3), (5, 4), (5, 5), (5, 6),
        (10, 3), (10, 4), (10, 5),
        (15, 3), (15, 4), (15, 5), (15, 6),
        (20, 3), (20, 4), (20, 5),
        (7, 10), (8, 10), (9, 10),
        (16, 10), (17, 10), (18, 10),
        (11, 14), (12, 14), (13, 14)
    ]

    walls.update(obstacles)
    return walls


WALLS = make_building()


def get_neighbors(position, blocked=None):
    if blocked is None:
        blocked = set()

    x, y = position
    possible = [
        (x + 1, y),
        (x - 1, y),
        (x, y + 1),
        (x, y - 1)
    ]

    return [
        p for p in possible
        if 0 <= p[0] < COLS
        and 0 <= p[1] < ROWS
        and p not in WALLS
        and p not in blocked
    ]


def heuristic(position):
    return min(
        abs(position[0] - ex) + abs(position[1] - ey)
        for ex, ey in EXITS
    )


def reconstruct_path(parent, current):
    path = []

    while current in parent:
        path.append(current)
        current = parent[current]

    path.reverse()
    return path


# Breadth-First Search
def bfs(start, fire, blocked=None):
    if blocked is None:
        blocked = set()

    queue = deque([start])
    visited = {start}
    parent = {}

    while queue:
        current = queue.popleft()

        if current in EXITS:
            return reconstruct_path(parent, current)

        for neighbor in get_neighbors(current, blocked):
            if neighbor not in visited and neighbor not in fire:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    return []


# Depth-First Search: explores one branch deeply before backtracking
# A* Search
def astar(start, fire, blocked=None):
    if blocked is None:
        blocked = set()

    counter = 0
    priority_queue = [(heuristic(start), 0, counter, start)]
    parent = {}
    cost = {start: 0}
    visited = set()

    while priority_queue:
        _, current_cost, _, current = heapq.heappop(priority_queue)

        if current in visited:
            continue

        visited.add(current)

        if current in EXITS:
            return reconstruct_path(parent, current)

        for neighbor in get_neighbors(current, blocked):
            if neighbor in fire or neighbor in visited:
                continue

            new_cost = current_cost + 1

            if neighbor not in cost or new_cost < cost[neighbor]:
                cost[neighbor] = new_cost
                parent[neighbor] = current
                counter += 1
                priority = new_cost + heuristic(neighbor)
                heapq.heappush(
                    priority_queue,
                    (priority, new_cost, counter, neighbor)
                )

    return []


# Greedy Best-First Heuristic Search
def heuristic_search(start, fire, blocked=None):
    if blocked is None:
        blocked = set()

    counter = 0
    priority_queue = [(heuristic(start), counter, start)]
    visited = {start}
    parent = {}

    while priority_queue:
        _, _, current = heapq.heappop(priority_queue)

        if current in EXITS:
            return reconstruct_path(parent, current)

        for neighbor in get_neighbors(current, blocked):
            if neighbor not in visited and neighbor not in fire:
                visited.add(neighbor)
                parent[neighbor] = current
                counter += 1
                heapq.heappush(
                    priority_queue,
                    (heuristic(neighbor), counter, neighbor)
                )

    return []


def find_path(start, algorithm, fire, blocked=None):
    if blocked is None:
        blocked = set()

    if start in WALLS or start in fire or start in EXITS:
        return []

    if algorithm == "BFS":
        return bfs(start, fire, blocked)
    if algorithm == "A*":
        return astar(start, fire, blocked)
    if algorithm == "Heuristic":
        return heuristic_search(start, fire, blocked)

    return []


class Simulator:
    def __init__(self):
        self.total_people = 15
        self.algorithm = "A*"
        self.reset()

    def reset(self):
        self.people = []
        self.active = []
        self.fire = {(8, 7), (18, 8)}
        self.evacuated = 0
        self.running = False
        self.move_count = 0

        available = [
            (x, y)
            for y in range(1, ROWS - 1)
            for x in range(1, COLS - 1)
            if (x, y) not in WALLS
            and (x, y) not in self.fire
            and (x, y) not in EXITS
        ]

        random.shuffle(available)

        for position in available[:self.total_people]:
            self.people.append(position)
            self.active.append(True)

    def set_algorithm(self, algorithm):
        if algorithm in ("BFS", "A*", "Heuristic"):
            self.algorithm = algorithm

    def add_fire(self, x, y):
        position = (int(x), int(y))

        if (
            0 <= position[0] < COLS
            and 0 <= position[1] < ROWS
            and position not in WALLS
            and position not in EXITS
            and position not in self.people
        ):
            self.fire.add(position)
            return True

        return False

    def start(self):
        self.running = True

    def pause(self):
        self.running = False

    def step(self):
        if not self.running:
            return

        occupied = {
            self.people[i]
            for i in range(len(self.people))
            if self.active[i]
        }

        for i in range(len(self.people)):
            if not self.active[i]:
                continue

            current = self.people[i]
            blocked = occupied - {current}

            path = find_path(
                current,
                self.algorithm,
                self.fire,
                blocked
            )

            if not path:
                continue

            next_position = path[0]

            if next_position in occupied:
                continue

            occupied.remove(current)
            self.people[i] = next_position
            occupied.add(next_position)

            if next_position in EXITS:
                self.active[i] = False
                occupied.remove(next_position)
                self.evacuated += 1

        self.move_count += 1

        if self.evacuated == len(self.people):
            self.running = False

    def state(self):
        return {
            "cols": COLS,
            "rows": ROWS,
            "walls": [list(p) for p in sorted(WALLS)],
            "exits": [list(p) for p in EXITS],
            "fire": [list(p) for p in sorted(self.fire)],
            "people": [
                {
                    "x": p[0],
                    "y": p[1],
                    "active": self.active[i]
                }
                for i, p in enumerate(self.people)
            ],
            "total": len(self.people),
            "evacuated": self.evacuated,
            "remaining": sum(self.active),
            "algorithm": self.algorithm,
            "running": self.running,
            "move_count": self.move_count
        }
