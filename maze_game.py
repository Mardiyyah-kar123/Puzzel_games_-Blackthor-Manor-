
# ============================================================
# PROJECT 2: MAZE ESCAPE
# Artificial Intelligence - Search Algorithms
# BFS, DFS, UCS and A*
# Graphical Visualization using Tkinter
# ============================================================

import tkinter as tk
from tkinter import ttk
from collections import deque
import heapq
import time
from itertools import count


# ------------------------------------------------------------
# 1. PROBLEM DEFINITION
# ------------------------------------------------------------

# 0 = Open path
# 1 = Wall
# S = Starting position
# G = Goal position

MAZE = [
    "S.#...#...",
    "#.#.#.#.#.",
    "#...#...#.",
    "###.###.#.",
    "......#...",
    ".#####.###.",
    "....#.....",
    "###.###.#..",
    "........#..",
    "#######...G"
]

ROWS = len(MAZE)
COLS = len(MAZE[0])

START = (0, 0)
GOAL = (9, 9)


# ------------------------------------------------------------
# 2. GOAL TEST
# ------------------------------------------------------------

def is_goal(state):
    return state == GOAL


# ------------------------------------------------------------
# 3. CHECK WHETHER A POSITION IS VALID
# ------------------------------------------------------------

def is_valid(row, col):

    if row < 0 or row >= ROWS:
        return False

    if col < 0 or col >= COLS:
        return False

    return MAZE[row][col] != "#"


# ------------------------------------------------------------
# 4. GENERATE POSSIBLE NEXT POSITIONS
# ------------------------------------------------------------

def get_neighbors(state):

    row, col = state

    # Up, Down, Left, Right
    directions = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    neighbors = []

    for dr, dc in directions:

        new_row = row + dr
        new_col = col + dc

        if is_valid(new_row, new_col):

            neighbors.append((new_row, new_col))

    return neighbors


# ------------------------------------------------------------
# 5. HEURISTIC FUNCTION FOR A*
# ------------------------------------------------------------

def heuristic(state):

    row, col = state
    goal_row, goal_col = GOAL

    # Manhattan Distance
    return abs(row - goal_row) + abs(col - goal_col)


# ------------------------------------------------------------
# 6. RECONSTRUCT THE SOLUTION PATH
# ------------------------------------------------------------

def reconstruct_path(came_from, goal):

    path = []
    current = goal

    while current is not None:

        path.append(current)
        current = came_from[current]

    path.reverse()

    return path


# ------------------------------------------------------------
# 7. SEARCH ALGORITHMS
# ------------------------------------------------------------

def search(algorithm):

    start_time = time.perf_counter()

    came_from = {START: None}
    explored = []
    visited = {START}

    nodes = [{
        "state": START,
        "parent": None,
        "depth": 0
    }]
    state_to_id = {START: 0}
    snapshots = []

    if algorithm == "BFS":
        frontier = deque([START])

    elif algorithm == "DFS":
        frontier = [START]

    else:
        priority_counter = count()
        frontier = [(0, next(priority_counter), 0, START)]
        costs = {START: 0}

    def frontier_states():
        if algorithm in ("BFS", "DFS"):
            return list(frontier)

        current_entries = []
        seen = set()
        for priority, order, current_cost, state in sorted(frontier):
            if current_cost == costs.get(state) and state not in seen:
                current_entries.append(state)
                seen.add(state)
        return current_entries

    while frontier:

        if algorithm == "BFS":
            current = frontier.popleft()
            current_cost = len(reconstruct_path(came_from, current)) - 1

        elif algorithm == "DFS":
            current = frontier.pop()
            current_cost = len(reconstruct_path(came_from, current)) - 1

        else:
            priority, order, current_cost, current = heapq.heappop(frontier)

            if current_cost != costs[current]:
                continue

        explored.append(current)

        if is_goal(current):
            path = reconstruct_path(came_from, current)
            current_frontier = frontier_states()
            snapshots.append({
                "frontier": current_frontier,
                "visited": list(explored),
                "frontier_count": len(current_frontier),
                "visited_count": len(explored)
            })

            return {
                "path": path,
                "explored": explored,
                "visited_count": len(visited),
                "cost": len(path) - 1,
                "time": time.perf_counter() - start_time,
                "nodes": nodes,
                "snapshots": snapshots
            }

        neighbors = get_neighbors(current)

        if algorithm == "DFS":
            neighbors = list(reversed(neighbors))

        for neighbor in neighbors:

            if algorithm in ("BFS", "DFS"):

                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current

                    parent_id = state_to_id[current]
                    child_id = len(nodes)
                    state_to_id[neighbor] = child_id
                    nodes.append({
                        "state": neighbor,
                        "parent": parent_id,
                        "depth": nodes[parent_id]["depth"] + 1
                    })

                    frontier.append(neighbor)

            else:
                new_cost = current_cost + 1

                if neighbor not in costs or new_cost < costs[neighbor]:
                    costs[neighbor] = new_cost
                    visited.add(neighbor)
                    came_from[neighbor] = current

                    if neighbor in state_to_id:
                        child_id = state_to_id[neighbor]
                        nodes[child_id]["parent"] = state_to_id[current]
                        nodes[child_id]["depth"] = new_cost
                    else:
                        parent_id = state_to_id[current]
                        child_id = len(nodes)
                        state_to_id[neighbor] = child_id
                        nodes.append({
                            "state": neighbor,
                            "parent": parent_id,
                            "depth": new_cost
                        })

                    if algorithm == "UCS":
                        priority = new_cost
                    else:
                        priority = new_cost + heuristic(neighbor)

                    heapq.heappush(
                        frontier,
                        (priority, next(priority_counter), new_cost, neighbor)
                    )

        current_frontier = frontier_states()
        snapshots.append({
            "frontier": current_frontier,
            "visited": list(explored),
            "frontier_count": len(current_frontier),
            "visited_count": len(explored)
        })

    return {
        "path": [],
        "explored": explored,
        "visited_count": len(visited),
        "cost": 0,
        "time": time.perf_counter() - start_time,
        "nodes": nodes,
        "snapshots": snapshots
    }

# ------------------------------------------------------------
# 8. GRAPHICAL APPLICATION
# ------------------------------------------------------------

class MazeApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Maze Escape - AI Search Algorithms")
        self.root.geometry("1050x780")
        self.root.minsize(900, 700)

        self.algorithm = "BFS"
        self.results = {}
        self.current_step = 0

        self.cell_size = 42

        self.create_interface()
        self.run_all_algorithms()

    # --------------------------------------------------------
    # CREATE INTERFACE
    # --------------------------------------------------------

    def create_interface(self):

        tk.Label(
            self.root,
            text="MAZE ESCAPE",
            font=("Arial", 22, "bold")
        ).pack(pady=10)

        tk.Label(
            self.root,
            text="Find a path from Start (S) to Goal (G)",
            font=("Arial", 11)
        ).pack()

        controls = tk.Frame(self.root)
        controls.pack(pady=12)

        tk.Label(
            controls,
            text="Select Algorithm:",
            font=("Arial", 11, "bold")
        ).pack(side="left", padx=5)

        self.algorithm_box = ttk.Combobox(
            controls,
            values=["BFS", "DFS", "UCS", "A*"],
            state="readonly",
            width=10
        )

        self.algorithm_box.set("BFS")
        self.algorithm_box.pack(side="left", padx=5)

        ttk.Button(
            controls,
            text="Run Algorithm",
            command=self.select_algorithm
        ).pack(side="left", padx=5)

        ttk.Button(
            controls,
            text="Previous Step",
            command=self.previous_step
        ).pack(side="left", padx=5)

        ttk.Button(
            controls,
            text="Next Step",
            command=self.next_step
        ).pack(side="left", padx=5)

        ttk.Button(
            controls,
            text="Reset",
            command=self.reset
        ).pack(side="left", padx=5)

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=10)

        self.maze_tab = tk.Frame(self.tabs)
        self.exploration_tab = tk.Frame(self.tabs)
        self.comparison_tab = tk.Frame(self.tabs)

        self.tabs.add(self.maze_tab, text="Maze Solution")
        self.tabs.add(
            self.exploration_tab,
            text="Search Tree"
        )
        self.tabs.add(
            self.comparison_tab,
            text="Algorithm Comparison"
        )

        self.create_maze_tab()
        self.create_exploration_tab()
        self.create_comparison_tab()

    # --------------------------------------------------------
    # DRAW THE MAZE
    # --------------------------------------------------------

    def create_maze_tab(self):

        width = COLS * self.cell_size
        height = ROWS * self.cell_size

        self.maze_canvas = tk.Canvas(
            self.maze_tab,
            width=width,
            height=height,
            bg="white"
        )

        self.maze_canvas.pack(pady=15)

        self.step_label = tk.Label(
            self.maze_tab,
            text="Step 0",
            font=("Arial", 14, "bold")
        )
        self.step_label.pack(pady=5)

        self.status_label = tk.Label(
            self.maze_tab,
            text="Starting position",
            font=("Arial", 11)
        )
        self.status_label.pack()

        tk.Label(
            self.maze_tab,
            text="Black = Wall | White = Open | "
                 "Green = Solution | Blue = Current Position",
            font=("Arial", 10)
        ).pack(pady=8)

    def draw_maze(self, canvas, path=None, current=None):

        canvas.delete("all")

        path_set = set(path or [])

        for row in range(ROWS):

            for col in range(COLS):

                x1 = col * self.cell_size
                y1 = row * self.cell_size

                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                position = (row, col)

                if MAZE[row][col] == "#":
                    color = "black"

                elif position == START:
                    color = "lightblue"

                elif position == GOAL:
                    color = "gold"

                elif position == current:
                    color = "deepskyblue"

                elif position in path_set:
                    color = "lightgreen"

                else:
                    color = "white"

                canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline="gray"
                )

                if position == START:
                    label = "S"

                elif position == GOAL:
                    label = "G"

                else:
                    label = ""

                if label:
                    canvas.create_text(
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        text=label,
                        font=("Arial", 14, "bold")
                    )

    def update_maze(self):

        result = self.results[self.algorithm]
        path = result["path"]

        if not path:
            return

        current = path[self.current_step]

        self.draw_maze(
            self.maze_canvas,
            path,
            current
        )

        self.step_label.config(
            text=f"Step {self.current_step} of {len(path) - 1}"
        )

        if self.current_step == 0:
            message = "Start position"

        elif is_goal(current):
            message = "SUCCESS! The goal has been reached!"

        else:
            message = f"Moving to position {current}"

        self.status_label.config(text=message)

    # --------------------------------------------------------
    # SEARCH EXPLORATION TAB
    # --------------------------------------------------------

# --------------------------------------------------------
    # SEARCH TREE TAB
    # --------------------------------------------------------

    def create_exploration_tab(self):

        container = tk.PanedWindow(
            self.exploration_tab,
            orient=tk.HORIZONTAL,
            sashwidth=6,
            bg="#dddddd"
        )
        container.pack(fill="both", expand=True, padx=8, pady=8)

        graph_frame = tk.LabelFrame(
            container,
            text="Search Tree",
            font=("Arial", 11, "bold")
        )
        table_frame = tk.LabelFrame(
            container,
            text="Frontier and Visited",
            font=("Arial", 11, "bold"),
            padx=6,
            pady=6
        )

        container.add(graph_frame, minsize=500, stretch="always")
        container.add(table_frame, minsize=260, width=310)

        self.exploration_canvas = tk.Canvas(
            graph_frame,
            bg="white",
            width=620,
            height=470
        )
        xbar = ttk.Scrollbar(
            graph_frame, orient="horizontal",
            command=self.exploration_canvas.xview
        )
        ybar = ttk.Scrollbar(
            graph_frame, orient="vertical",
            command=self.exploration_canvas.yview
        )
        self.exploration_canvas.configure(
            xscrollcommand=xbar.set,
            yscrollcommand=ybar.set
        )
        self.exploration_canvas.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")
        graph_frame.rowconfigure(0, weight=1)
        graph_frame.columnconfigure(0, weight=1)

        tk.Label(
            graph_frame,
            text="Blue = Start | Green = Solution Path | Gold = Goal",
            font=("Arial", 9)
        ).grid(row=2, column=0, pady=5)

        tk.Label(
            table_frame,
            text="Nodes waiting to be explored:",
            font=("Arial", 9, "bold")
        ).pack(anchor="w")
        self.frontier_count_label = tk.Label(
            table_frame, text="Frontier: 0"
        )
        self.frontier_count_label.pack(anchor="w")
        self.frontier_list = tk.Listbox(
            table_frame, height=10, font=("Consolas", 9)
        )
        self.frontier_list.pack(fill="x", pady=(2, 8))

        tk.Label(
            table_frame,
            text="Nodes already explored:",
            font=("Arial", 9, "bold")
        ).pack(anchor="w")
        self.visited_count_label = tk.Label(
            table_frame, text="Visited: 0"
        )
        self.visited_count_label.pack(anchor="w")
        self.visited_list = tk.Listbox(
            table_frame, height=10, font=("Consolas", 9)
        )
        self.visited_list.pack(fill="x", pady=(2, 8))

        self.search_step_label = tk.Label(
            table_frame, text="Search step: 0"
        )
        self.search_step_label.pack(pady=4)

        buttons = tk.Frame(table_frame)
        buttons.pack(fill="x", pady=4)

        ttk.Button(
            buttons, text="Previous",
            command=self.previous_search_step
        ).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(
            buttons, text="Next",
            command=self.next_search_step
        ).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(
            buttons, text="Reset",
            command=self.reset_search_view
        ).pack(side="left", expand=True, fill="x", padx=2)

        self.search_step = 0

    def update_exploration(self):
        self.draw_search_tree()
        self.update_search_tables()

    def draw_search_tree(self):

        canvas = self.exploration_canvas
        canvas.delete("all")

        if not self.results:
            return

        result = self.results[self.algorithm]
        nodes = result.get("nodes", [])

        if not nodes:
            return

        levels = {}
        for node_id, node in enumerate(nodes):
            levels.setdefault(node["depth"], []).append(node_id)

        positions = {}
        horizontal_gap = 115
        vertical_gap = 105
        margin_x = 65
        margin_y = 75

        max_width = 700
        max_height = 550

        for depth, ids in levels.items():
            level_width = max(1, len(ids) - 1) * horizontal_gap
            start_x = max(margin_x, (700 - level_width) / 2)

            for index, node_id in enumerate(ids):
                x = start_x + index * horizontal_gap
                y = margin_y + depth * vertical_gap
                positions[node_id] = (x, y)
                max_width = max(max_width, x + 80)
                max_height = max(max_height, y + 80)

        canvas.configure(scrollregion=(0, 0, max_width, max_height))

        for node_id, node in enumerate(nodes):
            parent_id = node["parent"]
            if parent_id is None or parent_id not in positions:
                continue

            x1, y1 = positions[parent_id]
            x2, y2 = positions[node_id]
            canvas.create_line(
                x1, y1 + 20, x2, y2 - 20,
                fill="#888888", width=2
            )

        path_states = set(result["path"])

        for node_id, node in enumerate(nodes):
            x, y = positions[node_id]
            state = node["state"]

            if is_goal(state):
                fill = "gold"
            elif state in path_states:
                fill = "lightgreen"
            elif node_id == 0:
                fill = "lightblue"
            else:
                fill = "#eeeeee"

            canvas.create_oval(
                x - 35, y - 20, x + 35, y + 20,
                fill=fill, outline="#333333", width=2
            )
            canvas.create_text(
                x, y,
                text=f"N{node_id}",
                font=("Arial", 9, "bold")
            )
            canvas.create_text(
                x, y + 34,
                text=str(state),
                font=("Arial", 8)
            )

        canvas.create_text(
            12, 12, anchor="nw",
            text=f"{self.algorithm} SEARCH TREE",
            font=("Arial", 13, "bold")
        )

    def update_search_tables(self):

        if not self.results:
            return

        result = self.results[self.algorithm]
        snapshots = result.get("snapshots", [])

        self.frontier_list.delete(0, tk.END)
        self.visited_list.delete(0, tk.END)

        if not snapshots:
            self.search_step_label.config(text="No search steps")
            return

        self.search_step = max(
            0, min(self.search_step, len(snapshots) - 1)
        )
        snapshot = snapshots[self.search_step]

        self.search_step_label.config(
            text=f"Search step: {self.search_step + 1}/{len(snapshots)}"
        )
        self.frontier_count_label.config(
            text=f"Frontier: {snapshot['frontier_count']} nodes"
        )
        self.visited_count_label.config(
            text=f"Visited: {snapshot['visited_count']} nodes"
        )

        for state in snapshot["frontier"][:30]:
            self.frontier_list.insert(tk.END, str(state))
        if snapshot["frontier_count"] > 30:
            self.frontier_list.insert(tk.END, "...")

        for state in snapshot["visited"][-30:]:
            self.visited_list.insert(tk.END, str(state))
        if snapshot["visited_count"] > 30:
            self.visited_list.insert(tk.END, "... earlier visited states")

    def previous_search_step(self):
        if self.search_step > 0:
            self.search_step -= 1
            self.update_search_tables()

    def next_search_step(self):
        snapshots = self.results[self.algorithm].get("snapshots", [])
        if self.search_step < len(snapshots) - 1:
            self.search_step += 1
            self.update_search_tables()

    def reset_search_view(self):
        self.search_step = 0
        self.update_search_tables()

    # --------------------------------------------------------
    # COMPARISON TAB
    # --------------------------------------------------------

    def create_comparison_tab(self):

        tk.Label(
            self.comparison_tab,
            text="SEARCH ALGORITHM PERFORMANCE",
            font=("Arial", 16, "bold")
        ).pack(pady=15)

        columns = (
            "Algorithm",
            "Explored States",
            "Solution Moves",
            "Path Cost",
            "Time (seconds)"
        )

        self.table = ttk.Treeview(
            self.comparison_tab,
            columns=columns,
            show="headings",
            height=6
        )

        for column in columns:

            self.table.heading(column, text=column)
            self.table.column(
                column,
                width=165,
                anchor="center"
            )

        self.table.pack(pady=15, padx=10, fill="x")

        explanation = (
            "BFS: Explores positions level by level.\n\n"
            "DFS: Explores deeper paths before backtracking.\n\n"
            "UCS: Selects the lowest accumulated path cost.\n\n"
            "A*: Combines path cost with a heuristic estimate "
            "of the remaining distance."
        )

        tk.Label(
            self.comparison_tab,
            text=explanation,
            font=("Arial", 11),
            justify="left"
        ).pack(pady=15)

    # --------------------------------------------------------
    # RUN AND COMPARE ALL ALGORITHMS
    # --------------------------------------------------------

    def run_all_algorithms(self):

        self.results = {}

        for algorithm in ["BFS", "DFS", "UCS", "A*"]:

            self.results[algorithm] = search(algorithm)

        self.update_comparison()
        self.update_maze()
        self.update_exploration()

    def update_comparison(self):

        for item in self.table.get_children():
            self.table.delete(item)

        for algorithm, result in self.results.items():

            moves = (
                len(result["path"]) - 1
                if result["path"] else 0
            )

            self.table.insert(
                "",
                "end",
                values=(
                    algorithm,
                    result["visited_count"],
                    moves,
                    result["cost"],
                    f"{result['time']:.8f}"
                )
            )

    # --------------------------------------------------------
    # BUTTON FUNCTIONS
    # --------------------------------------------------------

    def select_algorithm(self):

        self.algorithm = self.algorithm_box.get()
        self.current_step = 0
        self.search_step = 0

        self.update_maze()
        self.update_exploration()

    def next_step(self):

        path = self.results[self.algorithm]["path"]

        if self.current_step < len(path) - 1:

            self.current_step += 1
            self.update_maze()

    def previous_step(self):

        if self.current_step > 0:

            self.current_step -= 1
            self.update_maze()

    def reset(self):

        self.current_step = 0
        self.update_maze()


# ------------------------------------------------------------
# 9. START APPLICATION
# ------------------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()
    app = MazeApp(root)
    root.mainloop()
