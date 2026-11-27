
# ============================================================
# PROJECT 1: WATER JUG PROBLEM
# Artificial Intelligence - Search Algorithms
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

JUG1_CAPACITY = 3
JUG2_CAPACITY = 5
GOAL_AMOUNT = 4

INITIAL_STATE = (0, 0)


# ------------------------------------------------------------
# 2. GOAL TEST
# ------------------------------------------------------------

def is_goal(state):
    return state[1] == GOAL_AMOUNT


# ------------------------------------------------------------
# 3. GENERATE POSSIBLE NEXT STATES
# ------------------------------------------------------------

def get_neighbors(state):

    jug1, jug2 = state
    neighbors = []

    if jug1 < JUG1_CAPACITY:
        neighbors.append(((3, jug2), "Fill 3L jug"))

    if jug2 < JUG2_CAPACITY:
        neighbors.append(((jug1, 5), "Fill 5L jug"))

    if jug1 > 0:
        neighbors.append(((0, jug2), "Empty 3L jug"))

    if jug2 > 0:
        neighbors.append(((jug1, 0), "Empty 5L jug"))

    # Pour from 3L jug into 5L jug
    if jug1 > 0 and jug2 < JUG2_CAPACITY:
        amount = min(jug1, 5 - jug2)
        neighbors.append((
            (jug1 - amount, jug2 + amount),
            "Pour 3L into 5L"
        ))

    # Pour from 5L jug into 3L jug
    if jug2 > 0 and jug1 < JUG1_CAPACITY:
        amount = min(jug2, 3 - jug1)
        neighbors.append((
            (jug1 + amount, jug2 - amount),
            "Pour 5L into 3L"
        ))

    return neighbors


# ------------------------------------------------------------
# 4. RECONSTRUCT SOLUTION PATH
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
# 5. SEARCH ALGORITHMS
# ------------------------------------------------------------

def search(algorithm):

    start_time = time.perf_counter()

    came_from = {INITIAL_STATE: None}
    actions = {}
    explored = []
    visited = {INITIAL_STATE}

    # Each discovered state becomes a node in the search tree.
    nodes = [{
        "state": INITIAL_STATE,
        "parent": None,
        "depth": 0
    }]
    state_to_id = {INITIAL_STATE: 0}
    snapshots = []

    if algorithm == "BFS":
        frontier = deque([INITIAL_STATE])

    elif algorithm == "DFS":
        frontier = [INITIAL_STATE]

    else:
        priority_counter = count()
        frontier = [(0, next(priority_counter), 0, INITIAL_STATE)]
        costs = {INITIAL_STATE: 0}

    def frontier_states():
        if algorithm == "BFS" or algorithm == "DFS":
            return list(frontier)
        return [
            entry[3] for entry in sorted(frontier)
            if entry[2] == costs.get(entry[3])
        ]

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
                "actions": actions,
                "explored": explored,
                "visited_count": len(visited),
                "time": time.perf_counter() - start_time,
                "cost": len(path) - 1,
                "nodes": nodes,
                "snapshots": snapshots
            }

        neighbors = get_neighbors(current)

        if algorithm == "DFS":
            neighbors = list(reversed(neighbors))

        for neighbor, action in neighbors:

            if algorithm in ("BFS", "DFS"):

                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    actions[neighbor] = action

                    parent_id = state_to_id[current]
                    child_id = len(nodes)
                    state_to_id[neighbor] = child_id
                    nodes.append({
                        "state": neighbor,
                        "parent": parent_id,
                        "depth": nodes[parent_id]["depth"] + 1
                    })

                    if algorithm == "BFS":
                        frontier.append(neighbor)
                    else:
                        frontier.append(neighbor)

            else:
                new_cost = current_cost + 1

                if neighbor not in costs or new_cost < costs[neighbor]:
                    costs[neighbor] = new_cost
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    actions[neighbor] = action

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

                    heapq.heappush(
                        frontier,
                        (new_cost, next(priority_counter), new_cost, neighbor)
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
        "actions": {},
        "explored": explored,
        "visited_count": len(visited),
        "time": time.perf_counter() - start_time,
        "cost": 0,
        "nodes": nodes,
        "snapshots": snapshots
    }

    # This helper is defined locally below in the actual function.

# ------------------------------------------------------------
# 6. GRAPHICAL APPLICATION
# ------------------------------------------------------------

class WaterJugApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Water Jug Problem - AI Search")
        self.root.geometry("1000x760")
        self.root.minsize(850, 650)

        self.algorithm = "BFS"
        self.results = {}
        self.current_step = 0

        self.create_interface()
        self.run_all_algorithms()

    # --------------------------------------------------------
    # CREATE INTERFACE
    # --------------------------------------------------------

    def create_interface(self):

        title = tk.Label(
            self.root,
            text="WATER JUG PROBLEM",
            font=("Arial", 22, "bold")
        )
        title.pack(pady=10)

        subtitle = tk.Label(
            self.root,
            text="AI Search Algorithms | 3L Jug and 5L Jug | Goal: 4L",
            font=("Arial", 11)
        )
        subtitle.pack()

        controls = tk.Frame(self.root)
        controls.pack(pady=12)

        tk.Label(
            controls,
            text="Select Algorithm:",
            font=("Arial", 11, "bold")
        ).pack(side="left", padx=5)

        self.algorithm_box = ttk.Combobox(
            controls,
            values=["BFS", "DFS", "UCS"],
            state="readonly",
            width=12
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

        self.simulation_tab = tk.Frame(self.tabs)
        self.graph_tab = tk.Frame(self.tabs)
        self.comparison_tab = tk.Frame(self.tabs)

        self.tabs.add(self.simulation_tab, text="Water Simulation")
        self.tabs.add(self.graph_tab, text="Search Tree")
        self.tabs.add(self.comparison_tab, text="Algorithm Comparison")

        self.create_simulation_tab()
        self.create_graph_tab()
        self.create_comparison_tab()

    # --------------------------------------------------------
    # SIMULATION TAB
    # --------------------------------------------------------

    def create_simulation_tab(self):

        self.sim_canvas = tk.Canvas(
            self.simulation_tab,
            width=800,
            height=360,
            bg="white"
        )
        self.sim_canvas.pack(pady=15)

        self.step_label = tk.Label(
            self.simulation_tab,
            text="Step 0",
            font=("Arial", 16, "bold")
        )
        self.step_label.pack(pady=5)

        self.action_label = tk.Label(
            self.simulation_tab,
            text="Initial State: Both jugs are empty",
            font=("Arial", 12)
        )
        self.action_label.pack(pady=5)

        self.state_label = tk.Label(
            self.simulation_tab,
            text="",
            font=("Arial", 12)
        )
        self.state_label.pack(pady=5)

    # --------------------------------------------------------
    # DRAW WATER JUGS
    # --------------------------------------------------------

    def draw_jug(self, x, y, width, height, amount, capacity, name):

        canvas = self.sim_canvas

        canvas.create_text(
            x + width / 2,
            y - 25,
            text=name,
            font=("Arial", 14, "bold")
        )

        canvas.create_rectangle(
            x, y, x + width, y + height,
            outline="black",
            width=3
        )

        water_height = height * amount / capacity

        if amount > 0:
            canvas.create_rectangle(
                x + 3,
                y + height - water_height,
                x + width - 3,
                y + height - 3,
                fill="skyblue",
                outline=""
            )

        canvas.create_text(
            x + width / 2,
            y + height + 25,
            text=f"{amount}L / {capacity}L",
            font=("Arial", 12, "bold")
        )

    def update_simulation(self):

        if not self.results:
            return

        result = self.results[self.algorithm]
        path = result["path"]

        if not path:
            return

        state = path[self.current_step]

        self.sim_canvas.delete("all")

        self.draw_jug(
            220, 90, 130, 230,
            state[0], 3, "3 LITRE JUG"
        )

        self.draw_jug(
            490, 90, 150, 230,
            state[1], 5, "5 LITRE JUG"
        )

        self.step_label.config(
            text=f"Step {self.current_step} of {len(path) - 1}"
        )

        if self.current_step == 0:
            action = "Initial State: Both jugs are empty"
        else:
            action = result["actions"][state]

        self.action_label.config(text="Action: " + action)

        self.state_label.config(
            text=f"Current State: 3L Jug = {state[0]}L | "
                 f"5L Jug = {state[1]}L"
        )

        if is_goal(state):
            self.action_label.config(
                text="SUCCESS! Exactly 4 litres measured in the 5L jug!"
            )

    # --------------------------------------------------------
    # STATE-SPACE GRAPH TAB
    # --------------------------------------------------------

# --------------------------------------------------------
    # SEARCH TREE TAB
    # --------------------------------------------------------

    def create_graph_tab(self):

        container = tk.PanedWindow(
            self.graph_tab,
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

        self.graph_canvas = tk.Canvas(
            graph_frame,
            bg="white",
            width=620,
            height=470
        )
        xbar = ttk.Scrollbar(
            graph_frame, orient="horizontal",
            command=self.graph_canvas.xview
        )
        ybar = ttk.Scrollbar(
            graph_frame, orient="vertical",
            command=self.graph_canvas.yview
        )
        self.graph_canvas.configure(
            xscrollcommand=xbar.set,
            yscrollcommand=ybar.set
        )
        self.graph_canvas.grid(row=0, column=0, sticky="nsew")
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

    def draw_graph(self):
        self.draw_search_tree()
        self.update_search_tables()

    def draw_search_tree(self):

        canvas = self.graph_canvas
        canvas.delete("all")

        if not self.results:
            return

        result = self.results[self.algorithm]
        nodes = result.get("nodes", [])

        if not nodes:
            return

        # Arrange each depth on its own horizontal level.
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

        # Draw parent-to-child branches first.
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
                x - 37, y - 20, x + 37, y + 20,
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

        heading = tk.Label(
            self.comparison_tab,
            text="SEARCH ALGORITHM PERFORMANCE",
            font=("Arial", 16, "bold")
        )
        heading.pack(pady=15)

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
            height=5
        )

        for column in columns:

            self.table.heading(column, text=column)
            self.table.column(column, width=155, anchor="center")

        self.table.pack(pady=15, padx=10, fill="x")

        self.comparison_note = tk.Label(
            self.comparison_tab,
            text=(
                "BFS explores level by level.\n"
                "DFS explores deeper paths first.\n"
                "UCS selects the lowest-cost path."
            ),
            font=("Arial", 11),
            justify="left"
        )
        self.comparison_note.pack(pady=15)

    # --------------------------------------------------------
    # RUN ALL ALGORITHMS AND COMPARE
    # --------------------------------------------------------

    def run_all_algorithms(self):

        self.results = {}

        for algorithm in ["BFS", "DFS", "UCS"]:
            self.results[algorithm] = search(algorithm)

        self.update_comparison()

        self.update_simulation()
        self.draw_graph()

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

        self.update_simulation()
        self.draw_graph()

    def next_step(self):

        path = self.results[self.algorithm]["path"]

        if self.current_step < len(path) - 1:
            self.current_step += 1
            self.update_simulation()

    def previous_step(self):

        if self.current_step > 0:
            self.current_step -= 1
            self.update_simulation()

    def reset(self):

        self.current_step = 0
        self.update_simulation()


# ------------------------------------------------------------
# 7. START APPLICATION
# ------------------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()
    app = WaterJugApp(root)
    root.mainloop()

