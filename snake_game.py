
import tkinter as tk
from tkinter import ttk
from collections import deque
import heapq
from itertools import count
import time


# --------------------------------------------------
# 1. PROBLEM SETUP
# --------------------------------------------------

ROWS = 8
COLS = 8

START_BODY = ((4, 3), (4, 2))

PEARLS = [
    (1, 1),
    (1, 6),
    (6, 6),
    (6, 1),
    (3, 5)
]

MOVES = [
    (-1, 0, "Up"),
    (1, 0, "Down"),
    (0, -1, "Left"),
    (0, 1, "Right")
]

START_STATE = (START_BODY, 0)


# --------------------------------------------------
# 2. STATE REPRESENTATION
# --------------------------------------------------

# A state contains:
# - The complete snake body
# - The index of the next pearl to collect

def state_label(state):
    body, pearl_index = state
    head = body[0]

    return (
        f"H({head[0]},{head[1]}) "
        f"P{pearl_index} "
        f"L{len(body)}"
    )


def is_goal(state):
    body, pearl_index = state
    return pearl_index == len(PEARLS)


# --------------------------------------------------
# 3. GENERATE VALID NEXT STATES
# --------------------------------------------------

def get_neighbors(state):

    body, pearl_index = state
    head = body[0]

    neighbors = []

    for dr, dc, action in MOVES:

        new_head = (
            head[0] + dr,
            head[1] + dc
        )

        r, c = new_head

        # Check board boundaries.
        if not (0 <= r < ROWS and 0 <= c < COLS):
            continue

        # Check whether the snake collects the next pearl.
        eating = (
            pearl_index < len(PEARLS)
            and new_head == PEARLS[pearl_index]
        )

        # If the snake is not eating, its tail moves away.
        # Therefore, the old tail cell is not treated as occupied.
        if eating:
            occupied = body
        else:
            occupied = body[:-1]

        # Check collision with the snake's body.
        if new_head in occupied:
            continue

        # Grow when collecting a pearl.
        if eating:
            new_body = (new_head,) + body
            new_index = pearl_index + 1
        else:
            new_body = (new_head,) + body[:-1]
            new_index = pearl_index

        new_state = (new_body, new_index)

        neighbors.append((new_state, action))

    return neighbors


# --------------------------------------------------
# 4. A* HEURISTIC
# --------------------------------------------------

def heuristic(state):

    body, pearl_index = state

    if pearl_index >= len(PEARLS):
        return 0

    head = body[0]
    target = PEARLS[pearl_index]

    # Distance from the head to the next pearl.
    distance = (
        abs(head[0] - target[0])
        + abs(head[1] - target[1])
    )

    # Minimum Manhattan distances between the remaining pearls.
    for i in range(pearl_index, len(PEARLS) - 1):

        distance += (
            abs(PEARLS[i][0] - PEARLS[i + 1][0])
            + abs(PEARLS[i][1] - PEARLS[i + 1][1])
        )

    return distance


# --------------------------------------------------
# 5. SEARCH ALGORITHMS
# --------------------------------------------------

def search(algorithm):

    start_time = time.perf_counter()

    # Each node stores its state, parent, depth and path cost.
    nodes = [{
        "state": START_STATE,
        "parent": None,
        "depth": 0,
        "cost": 0
    }]

    state_to_id = {START_STATE: 0}
    best_cost = {START_STATE: 0}

    frontier = []
    tie_breaker = count()

    start_priority = 0

    if algorithm == "A*":
        start_priority = heuristic(START_STATE)

    heapq.heappush(
        frontier,
        (start_priority, next(tie_breaker), 0, 0)
    )

    visited = set()
    visited_order = []

    # Store small snapshots for the Frontier/Visited table.
    snapshots = []

    goal_id = None

    while frontier:

        priority, _, node_id, current_cost = heapq.heappop(frontier)

        state = nodes[node_id]["state"]

        # Ignore outdated entries.
        if current_cost != best_cost.get(state):
            continue

        if state in visited:
            continue

        visited.add(state)
        visited_order.append(node_id)

        # Check the goal.
        if is_goal(state):
            goal_id = node_id
            break

        # Expand the current state.
        for next_state, action in get_neighbors(state):

            new_cost = current_cost + 1

            # Do not revisit a state with an equal or better cost.
            if new_cost >= best_cost.get(next_state, float("inf")):
                continue

            best_cost[next_state] = new_cost

            if next_state in state_to_id:

                child_id = state_to_id[next_state]

                nodes[child_id]["parent"] = node_id
                nodes[child_id]["depth"] = new_cost
                nodes[child_id]["cost"] = new_cost

            else:

                child_id = len(nodes)
                state_to_id[next_state] = child_id

                nodes.append({
                    "state": next_state,
                    "parent": node_id,
                    "depth": new_cost,
                    "cost": new_cost
                })

            # BFS uses path cost as priority.
            # A* uses path cost + heuristic.
            if algorithm == "A*":
                new_priority = new_cost + heuristic(next_state)
            else:
                new_priority = new_cost

            heapq.heappush(
                frontier,
                (
                    new_priority,
                    next(tie_breaker),
                    child_id,
                    new_cost
                )
            )

        # Prepare the current frontier for display.
        valid_frontier = []

        for entry in sorted(frontier):
            _, _, frontier_id, frontier_cost = entry

            frontier_state = nodes[frontier_id]["state"]

            if frontier_cost != best_cost.get(frontier_state):
                continue

            if frontier_state in visited:
                continue

            if frontier_id not in valid_frontier:
                valid_frontier.append(frontier_id)

        # Keep the table readable.
        snapshots.append({
            "frontier": valid_frontier[:12],
            "visited": visited_order[-12:],
            "frontier_count": len(valid_frontier),
            "visited_count": len(visited_order)
        })

    # --------------------------------------------------
    # Reconstruct the solution path.
    # --------------------------------------------------

    path = []
    path_ids = []

    if goal_id is not None:

        current_id = goal_id

        while current_id is not None:

            path.append(nodes[current_id]["state"])
            path_ids.append(current_id)

            current_id = nodes[current_id]["parent"]

        path.reverse()
        path_ids.reverse()

    elapsed = time.perf_counter() - start_time

    return {
        "algorithm": algorithm,
        "nodes": nodes,
        "path": path,
        "path_ids": path_ids,
        "snapshots": snapshots,
        "visited_count": len(visited_order),
        "discovered_count": len(nodes),
        "moves": len(path) - 1 if path else 0,
        "cost": len(path) - 1 if path else 0,
        "time": elapsed,
        "found": goal_id is not None
    }


# --------------------------------------------------
# 6. RUN BOTH ALGORITHMS
# --------------------------------------------------

RESULTS = {
    "BFS": search("BFS"),
    "A*": search("A*")
}


# --------------------------------------------------
# 7. MAIN WINDOW
# --------------------------------------------------

root = tk.Tk()
root.title("Snake and Pearls - AI Search")
root.geometry("1250x780")
root.minsize(950, 650)

style = ttk.Style()
style.configure("TNotebook.Tab", padding=(15, 8))
style.configure("Treeview", rowheight=25)

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=10, pady=10)


# --------------------------------------------------
# 8. SIMULATION TAB
# --------------------------------------------------

simulation_tab = ttk.Frame(notebook)
notebook.add(simulation_tab, text="Snake Simulation")

sim_top = ttk.Frame(simulation_tab)
sim_top.pack(fill="x", padx=10, pady=8)

sim_status = ttk.Label(
    sim_top,
    text="Collect all five pearls!",
    font=("Arial", 13, "bold")
)
sim_status.pack(side="left")

sim_info = ttk.Label(
    sim_top,
    text="Green = Snake | Red = Next Pearl | Gold = Collected",
    font=("Arial", 10)
)
sim_info.pack(side="right")

CELL = 65
BOARD_SIZE = ROWS * CELL

sim_canvas = tk.Canvas(
    simulation_tab,
    width=BOARD_SIZE,
    height=BOARD_SIZE,
    bg="white",
    highlightthickness=1,
    highlightbackground="gray"
)
sim_canvas.pack(pady=10)

sim_index = 0
sim_algorithm = tk.StringVar(value="BFS")


def draw_simulation():

    result = RESULTS[sim_algorithm.get()]

    sim_canvas.delete("all")

    # Draw board.
    for r in range(ROWS):
        for c in range(COLS):

            x1 = c * CELL
            y1 = r * CELL
            x2 = x1 + CELL
            y2 = y1 + CELL

            sim_canvas.create_rectangle(
                x1, y1, x2, y2,
                outline="#cccccc",
                fill="white"
            )

    if not result["found"]:
        sim_status.config(text="No solution found.")
        return

    path = result["path"]

    if sim_index >= len(path):
        return

    body, pearl_index = path[sim_index]

    # Draw collected pearls.
    for pearl in PEARLS[:pearl_index]:

        r, c = pearl

        sim_canvas.create_oval(
            c * CELL + 20,
            r * CELL + 20,
            c * CELL + 45,
            r * CELL + 45,
            fill="gold",
            outline="orange"
        )

    # Draw next pearl.
    if pearl_index < len(PEARLS):

        r, c = PEARLS[pearl_index]

        sim_canvas.create_oval(
            c * CELL + 15,
            r * CELL + 15,
            c * CELL + 50,
            r * CELL + 50,
            fill="red",
            outline="darkred"
        )

    # Draw snake body.
    for i, (r, c) in enumerate(body):

        x1 = c * CELL + 5
        y1 = r * CELL + 5
        x2 = x1 + CELL - 10
        y2 = y1 + CELL - 10

        fill = "#16834a" if i == 0 else "#65bd83"

        sim_canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=fill,
            outline="darkgreen",
            width=2
        )

        if i == 0:
            sim_canvas.create_text(
                (x1 + x2) / 2,
                (y1 + y2) / 2,
                text="H",
                fill="white",
                font=("Arial", 14, "bold")
            )

    sim_status.config(
        text=(
            f"{sim_algorithm.get()} | "
            f"Step {sim_index + 1}/{len(path)} | "
            f"Pearls collected: {pearl_index}/5"
        )
    )


def next_simulation_step():

    global sim_index

    result = RESULTS[sim_algorithm.get()]

    if sim_index < len(result["path"]) - 1:
        sim_index += 1

    draw_simulation()


def previous_simulation_step():

    global sim_index

    if sim_index > 0:
        sim_index -= 1

    draw_simulation()


def reset_simulation():

    global sim_index

    sim_index = 0
    draw_simulation()


def change_simulation_algorithm(event=None):

    global sim_index

    sim_index = 0
    draw_simulation()


sim_controls = ttk.Frame(simulation_tab)
sim_controls.pack(pady=8)

ttk.Label(sim_controls, text="Algorithm:").pack(side="left", padx=5)

sim_choice = ttk.Combobox(
    sim_controls,
    textvariable=sim_algorithm,
    values=["BFS", "A*"],
    state="readonly",
    width=8
)
sim_choice.pack(side="left", padx=5)
sim_choice.bind("<<ComboboxSelected>>", change_simulation_algorithm)

ttk.Button(
    sim_controls,
    text="Previous Step",
    command=previous_simulation_step
).pack(side="left", padx=5)

ttk.Button(
    sim_controls,
    text="Next Step",
    command=next_simulation_step
).pack(side="left", padx=5)

ttk.Button(
    sim_controls,
    text="Reset",
    command=reset_simulation
).pack(side="left", padx=5)


# --------------------------------------------------
# 9. SEARCH TREE TAB
# --------------------------------------------------

tree_tab = ttk.Frame(notebook)
notebook.add(tree_tab, text="Search Tree")

tree_toolbar = ttk.Frame(tree_tab)
tree_toolbar.pack(fill="x", padx=10, pady=8)

tree_algorithm = tk.StringVar(value="BFS")
tree_step = tk.IntVar(value=0)

ttk.Label(
    tree_toolbar,
    text="Search Algorithm:"
).pack(side="left", padx=5)

tree_choice = ttk.Combobox(
    tree_toolbar,
    textvariable=tree_algorithm,
    values=["BFS", "A*"],
    state="readonly",
    width=8
)
tree_choice.pack(side="left", padx=5)

step_label = ttk.Label(
    tree_toolbar,
    text="Search step: 0"
)
step_label.pack(side="left", padx=20)

# Two side-by-side sections.
tree_area = ttk.Panedwindow(
    tree_tab,
    orient="horizontal"
)
tree_area.pack(fill="both", expand=True, padx=10, pady=5)

graph_frame = ttk.LabelFrame(
    tree_area,
    text="Search Tree Graph"
)

table_frame = ttk.LabelFrame(
    tree_area,
    text="Frontier and Visited Nodes"
)

tree_area.add(graph_frame, weight=3)
tree_area.add(table_frame, weight=2)

# Tree graph with scrollbars.
graph_canvas = tk.Canvas(
    graph_frame,
    bg="white",
    width=700,
    height=500
)

graph_xscroll = ttk.Scrollbar(
    graph_frame,
    orient="horizontal",
    command=graph_canvas.xview
)

graph_yscroll = ttk.Scrollbar(
    graph_frame,
    orient="vertical",
    command=graph_canvas.yview
)

graph_canvas.configure(
    xscrollcommand=graph_xscroll.set,
    yscrollcommand=graph_yscroll.set
)

graph_canvas.grid(row=0, column=0, sticky="nsew")
graph_yscroll.grid(row=0, column=1, sticky="ns")
graph_xscroll.grid(row=1, column=0, sticky="ew")

graph_frame.rowconfigure(0, weight=1)
graph_frame.columnconfigure(0, weight=1)

# Frontier and visited table.
table_description = ttk.Label(
    table_frame,
    text=(
        "Showing up to 12 nodes in each list.\n"
        "Counts show the full search totals."
    ),
    justify="left"
)
table_description.pack(anchor="w", padx=8, pady=8)

frontier_count_label = ttk.Label(
    table_frame,
    text="Frontier: 0"
)
frontier_count_label.pack(anchor="w", padx=8)

frontier_list = tk.Listbox(
    table_frame,
    height=10,
    font=("Consolas", 9)
)
frontier_list.pack(fill="x", padx=8, pady=4)

visited_count_label = ttk.Label(
    table_frame,
    text="Visited: 0"
)
visited_count_label.pack(anchor="w", padx=8)

visited_list = tk.Listbox(
    table_frame,
    height=10,
    font=("Consolas", 9)
)
visited_list.pack(fill="x", padx=8, pady=4)


def draw_tree():

    result = RESULTS[tree_algorithm.get()]
    nodes = result["nodes"]

    graph_canvas.delete("all")

    # Display only the first 70 discovered nodes so the
    # tree remains readable and does not become enormous.
    visible_limit = min(70, len(nodes))

    depth_groups = {}

    for node_id in range(visible_limit):

        depth = nodes[node_id]["depth"]

        depth_groups.setdefault(depth, []).append(node_id)

    positions = {}

    horizontal_gap = 125
    vertical_gap = 110
    margin = 70

    max_width = 1000
    max_height = 700

    for depth, ids in depth_groups.items():

        for index, node_id in enumerate(ids):

            x = margin + index * horizontal_gap
            y = margin + depth * vertical_gap

            positions[node_id] = (x, y)

            max_width = max(max_width, x + 100)
            max_height = max(max_height, y + 100)

    graph_canvas.configure(
        scrollregion=(0, 0, max_width, max_height)
    )

    # Draw parent-child connections.
    for node_id in range(1, visible_limit):

        parent_id = nodes[node_id]["parent"]

        if parent_id is None or parent_id not in positions:
            continue

        x1, y1 = positions[parent_id]
        x2, y2 = positions[node_id]

        graph_canvas.create_line(
            x1, y1 + 20,
            x2, y2 - 20,
            fill="#777777",
            width=2
        )

    # Highlight nodes in the current solution path.
    solution_ids = set(result["path_ids"])

    for node_id in range(visible_limit):

        x, y = positions[node_id]
        node = nodes[node_id]

        if node_id == 0:
            fill = "#d6e9ff"
        elif node_id in solution_ids:
            fill = "#b9e8c5"
        else:
            fill = "#eeeeee"

        if is_goal(node["state"]):
            fill = "#ffe08a"

        graph_canvas.create_oval(
            x - 38, y - 22,
            x + 38, y + 22,
            fill=fill,
            outline="#444444",
            width=2
        )

        graph_canvas.create_text(
            x, y,
            text=f"N{node_id}",
            font=("Arial", 9, "bold")
        )

        graph_canvas.create_text(
            x, y + 38,
            text=state_label(node["state"]),
            font=("Arial", 8)
        )

    graph_canvas.create_text(
        15, 15,
        anchor="nw",
        text=(
            "Root = starting state | "
            "Green = solution path | "
            "Gold = goal state"
        ),
        font=("Arial", 10, "bold"),
        fill="#333333"
    )

    if len(nodes) > visible_limit:
        graph_canvas.create_text(
            15, max_height - 25,
            anchor="sw",
            text=(
                f"Showing first {visible_limit} of "
                f"{len(nodes)} discovered nodes. "
                "Use the scrollbars to explore the tree."
            ),
            font=("Arial", 10),
            fill="#555555"
        )


def show_search_step():

    result = RESULTS[tree_algorithm.get()]
    snapshots = result["snapshots"]

    if not snapshots:
        return

    selected = max(0, min(tree_step.get(), len(snapshots) - 1))
    snapshot = snapshots[selected]

    tree_step.set(selected)

    step_label.config(
        text=f"Search step: {selected + 1}/{len(snapshots)}"
    )

    frontier_count_label.config(
        text=f"Frontier: {snapshot['frontier_count']} nodes"
    )

    visited_count_label.config(
        text=f"Visited: {snapshot['visited_count']} nodes"
    )

    frontier_list.delete(0, tk.END)
    visited_list.delete(0, tk.END)

    nodes = result["nodes"]

    for node_id in snapshot["frontier"]:

        frontier_list.insert(
            tk.END,
            f"N{node_id}: {state_label(nodes[node_id]['state'])}"
        )

    if snapshot["frontier_count"] > 12:
        frontier_list.insert(
            tk.END,
            "... more nodes in frontier"
        )

    for node_id in snapshot["visited"]:

        visited_list.insert(
            tk.END,
            f"N{node_id}: {state_label(nodes[node_id]['state'])}"
        )

    if snapshot["visited_count"] > 12:
        visited_list.insert(
            tk.END,
            "... earlier visited nodes"
        )


def previous_search_step():

    if tree_step.get() > 0:
        tree_step.set(tree_step.get() - 1)
        show_search_step()


def next_search_step():

    result = RESULTS[tree_algorithm.get()]
    maximum = len(result["snapshots"]) - 1

    if tree_step.get() < maximum:
        tree_step.set(tree_step.get() + 1)
        show_search_step()


def change_tree_algorithm(event=None):

    tree_step.set(0)
    draw_tree()
    show_search_step()


tree_choice.bind(
    "<<ComboboxSelected>>",
    change_tree_algorithm
)

# Navigation controls are placed INSIDE the Frontier and Visited panel.
# They are created after the callback functions above have been defined.
tree_buttons = ttk.Frame(table_frame)
tree_buttons.pack(fill="x", padx=8, pady=10)

ttk.Button(
    tree_buttons,
    text="Previous",
    command=previous_search_step
).pack(side="left", expand=True, fill="x", padx=3)

ttk.Button(
    tree_buttons,
    text="Next",
    command=next_search_step
).pack(side="left", expand=True, fill="x", padx=3)

ttk.Button(
    tree_buttons,
    text="Reset",
    command=lambda: (
        tree_step.set(0),
        show_search_step()
    )
).pack(side="left", expand=True, fill="x", padx=3)


# --------------------------------------------------
# 10. ALGORITHM COMPARISON TAB
# --------------------------------------------------

comparison_tab = ttk.Frame(notebook)
notebook.add(comparison_tab, text="Algorithm Comparison")

ttk.Label(
    comparison_tab,
    text="BFS vs A* Search Results",
    font=("Arial", 17, "bold")
).pack(pady=20)

comparison_table = ttk.Treeview(
    comparison_tab,
    columns=(
        "algorithm",
        "discovered",
        "visited",
        "moves",
        "cost",
        "time"
    ),
    show="headings",
    height=5
)

comparison_table.heading("algorithm", text="Algorithm")
comparison_table.heading("discovered", text="Discovered Nodes")
comparison_table.heading("visited", text="Visited Nodes")
comparison_table.heading("moves", text="Solution Moves")
comparison_table.heading("cost", text="Path Cost")
comparison_table.heading("time", text="Time (seconds)")

comparison_table.column("algorithm", width=100)
comparison_table.column("discovered", width=140)
comparison_table.column("visited", width=120)
comparison_table.column("moves", width=120)
comparison_table.column("cost", width=100)
comparison_table.column("time", width=130)

comparison_table.pack(padx=15, pady=10, fill="x")

for algorithm in ["BFS", "A*"]:

    result = RESULTS[algorithm]

    comparison_table.insert(
        "",
        tk.END,
        values=(
            algorithm,
            result["discovered_count"],
            result["visited_count"],
            result["moves"],
            result["cost"],
            f"{result['time']:.6f}"
        )
    )

comparison_explanation = ttk.Label(
    comparison_tab,
    text=(
        "BFS: explores states in increasing order of path depth.\n\n"
        "A*: uses f(n) = g(n) + h(n), where g(n) is the "
        "cost so far and h(n) estimates the remaining distance.\n\n"
        "Discovered nodes: states added to the search structure.\n"
        "Visited nodes: states actually removed from the frontier "
        "and expanded or checked by the algorithm.\n"
        "Solution moves: number of moves in the final path."
    ),
    font=("Arial", 11),
    justify="left"
)
comparison_explanation.pack(anchor="w", padx=30, pady=25)


# --------------------------------------------------
# 11. START THE APPLICATION
# --------------------------------------------------

draw_simulation()
draw_tree()
show_search_step()

root.mainloop()
