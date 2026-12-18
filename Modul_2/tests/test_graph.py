
from Modul_2.Graph.graph_manager import GraphManager
from Modul_2.Routing.routing_config import get_node_penalty
manager = GraphManager()

manager.load_nodes()
manager.load_edges()

print("\n========== GRAPH REPORT ==========")
print("Nodes:", manager.graph.number_of_nodes())
print("Edges:", manager.graph.number_of_edges())

print("\nSample edges:")
print(list(manager.graph.edges(data=True, keys=True))[:3])
print("\n========== GRAPH VALIDATION ==========")

missing_nodes = 0
invalid_costs = 0

for u, v, data in manager.graph.edges(data=True):

    if u not in manager.graph or v not in manager.graph:
        missing_nodes += 1

    if data["emergency_time_s"] <= 0:
        invalid_costs += 1

print("Missing nodes:", missing_nodes)
print("Invalid emergency costs:", invalid_costs)

print("Graph directed:", manager.graph.is_directed())
print("Graph multigraph:", manager.graph.is_multigraph())
from Modul_2.Routing.astar import find_path

print("\n========== A* ROUTING TEST ==========")

# Alegem două noduri existente din graf.
start = 16576141
goal = 16576142

path, total_time = find_path(manager.graph, start, goal)

if path:
    print("Route found!")
    print("Start:", start)
    print("Goal:", goal)
    print("Number of nodes:", len(path))
    print("Estimated emergency time:", round(total_time, 2), "seconds")
    print("Path:", path)
else:
    print("No route found.")
import networkx as nx

print("\n========== A* vs DIJKSTRA ==========")

dijkstra_time = nx.dijkstra_path_length(
    manager.graph,
    start,
    goal,
    weight=lambda u, v, data: min(
        edge["emergency_time_s"]
        for edge in data.values()
    )
)

print("A* time:", round(total_time, 4))
print("Dijkstra time:", round(dijkstra_time, 4))

print("Optimal:", abs(total_time - dijkstra_time) < 0.000001)
from collections import Counter

print("\n========== INTERSECTION ANALYSIS ==========")

node_types = Counter(
    data["node_type"]
    for _, data in manager.graph.nodes(data=True)
)

for node_type, count in node_types.most_common():
    print(f"{node_type}: {count}")

print("\nStreet count distribution:")

street_counts = Counter(
    data["street_count"]
    for _, data in manager.graph.nodes(data=True)
)

for count, frequency in sorted(street_counts.items()):
    print(f"{count} streets: {frequency} nodes")

from Modul_2.Routing.routing_config import get_node_penalty

print("\n========== INTERSECTION PENALTY TEST ==========")

test_nodes = [
    {"node_type": "TRAFFIC_SIGNALS", "street_count": 4},
    {"node_type": "STOP", "street_count": 3},
    {"node_type": "GIVE_WAY", "street_count": 3},
    {"node_type": "CROSSING", "street_count": 2},
    {"node_type": None, "street_count": 3},
    {"node_type": None, "street_count": 4},
    {"node_type": None, "street_count": 2},
]

for node in test_nodes:
    penalty = get_node_penalty(node)

    print(
        f"Type: {str(node['node_type']):16} "
        f"Streets: {node['street_count']} "
        f"Penalty: {penalty}s"
    )
print("\n========== A* WITH INTERSECTION PENALTIES ==========")

path, total_time = find_path(manager.graph, start, goal)

if path:
    print("Route:", path)
    print("Nodes:", len(path))
    print("Total time with penalties:", round(total_time, 4), "seconds")

    edge_time = 0.0
    penalty_time = 0.0

    for u, v in zip(path[:-1], path[1:]):
        parallel_edges = manager.graph.get_edge_data(u, v)

        edge_time += min(
            edge["emergency_time_s"]
            for edge in parallel_edges.values()
        )

    for node in path[1:-1]:
        penalty_time += get_node_penalty(manager.graph.nodes[node])

    print("Base edge time:", round(edge_time, 4), "seconds")
    print("Intersection penalties:", round(penalty_time, 4), "seconds")
    print("Calculated total:", round(edge_time + penalty_time, 4), "seconds")
else:
    print("No route found.")

import heapq
import math


def dijkstra_with_penalties(graph, start, goal):
    initial_state = (None, start)

    distances = {initial_state: 0.0}
    queue = [(0.0, initial_state)]

    while queue:
        current_cost, state = heapq.heappop(queue)

        if current_cost > distances[state]:
            continue

        previous, current = state

        if current == goal:
            return current_cost

        for neighbor in graph.neighbors(current):

            parallel_edges = graph.get_edge_data(current, neighbor)

            edge_cost = min(
                edge["emergency_time_s"]
                for edge in parallel_edges.values()
            )

            penalty = 0.0

            if previous is not None:
                penalty = get_node_penalty(graph.nodes[current])

            new_cost = current_cost + edge_cost + penalty
            next_state = (current, neighbor)

            if new_cost < distances.get(next_state, math.inf):
                distances[next_state] = new_cost
                heapq.heappush(queue, (new_cost, next_state))

    return math.inf


print("\n========== A* vs DIJKSTRA WITH PENALTIES ==========")

dijkstra_time = dijkstra_with_penalties(
    manager.graph,
    start,
    goal
)

print("A* time:", round(total_time, 4))
print("Dijkstra time:", round(dijkstra_time, 4))
print("Optimal:", abs(total_time - dijkstra_time) < 0.000001)

from Modul_2.Events.event_manager import EventManager

print("\n========== EVENT MANAGER TEST ==========")

event_manager = EventManager()

# Simulăm un accident care afectează două segmente.
event_id = event_manager.add_event(
    event_type="ACCIDENT",
    affected_edges=[
        (16576141, 13827389851, 0),
        (13827389851, 1096387419, 0)
    ],
    speed_factor=0.5,
    description="Accident rutier - test"
)

print("Created event:", event_id)

# Verificăm evenimentele active.
for event in event_manager.get_active_events():
    print(event)

# Dezactivăm evenimentul.
event_manager.remove_event(event_id)

print("Active events after removal:",
      len(event_manager.get_active_events()))
print("\n========== OPERATIONAL GRAPH TEST ==========")

event_manager = EventManager()

u = 16576141
v = 13827389851
key = 0

original_time = manager.graph[u][v][key]["emergency_time_s"]

# Simulăm reducerea vitezei la 50%.
event_manager.add_event(
    event_type="ACCIDENT",
    affected_edges=[(u, v, key)],
    speed_factor=0.5,
    description="Test reducere viteza"
)

operational_graph = event_manager.build_operational_graph(
    manager.graph
)

operational_time = operational_graph[u][v][key]["emergency_time_s"]

print("Original time:", round(original_time, 4), "seconds")
print("Operational time:", round(operational_time, 4), "seconds")
print("Original graph unchanged:",
      manager.graph[u][v][key]["emergency_time_s"] == original_time)

print("\n========== OVERLAPPING EVENTS TEST ==========")

event_manager = EventManager()

u = 16576141
v = 13827389851
key = 0

original_time = manager.graph[u][v][key]["emergency_time_s"]

# Două evenimente simultane.
event_a = event_manager.add_event(
    event_type="ACCIDENT",
    affected_edges=[(u, v, key)],
    speed_factor=0.5
)

event_b = event_manager.add_event(
    event_type="ROAD_WORK",
    affected_edges=[(u, v, key)],
    speed_factor=0.7
)

operational_graph = event_manager.build_operational_graph(
    manager.graph
)

operational_time = operational_graph[u][v][key]["emergency_time_s"]

print("Original time:", round(original_time, 4))
print("Operational time:", round(operational_time, 4))
print("Expected time:", round(original_time / 0.5, 4))

# Dezactivăm evenimentul cel mai restrictiv.
event_manager.remove_event(event_a)

operational_graph = event_manager.build_operational_graph(
    manager.graph
)

print(
    "Time after removing event A:",
    round(operational_graph[u][v][key]["emergency_time_s"], 4)
)

# Testăm blocajul.
event_manager.add_event(
    event_type="ROAD_CLOSURE",
    affected_edges=[(u, v, key)],
    speed_factor=0
)

operational_graph = event_manager.build_operational_graph(
    manager.graph
)

print("Edge exists in original:", manager.graph.has_edge(u, v, key))
print("Edge exists in operational:", operational_graph.has_edge(u, v, key))

print("\n========== A* OPERATIONAL REROUTING TEST ==========")

start = 16576141
goal = 16576142

# 1. Calculăm ruta inițială.
original_path, original_time = find_path(
    manager.graph,
    start,
    goal
)

print("Original route:", original_path)
print("Original time:", round(original_time, 4), "seconds")

# 2. Blocăm prima muchie a rutei inițiale.
blocked_edge = (
    original_path[0],
    original_path[1],
    0
)

event_manager = EventManager()

event_manager.add_event(
    event_type="ROAD_CLOSURE",
    affected_edges=[blocked_edge],
    speed_factor=0,
    description="Blocaj rutier - test rerutare"
)

# 3. Construim graful operațional.
operational_graph = event_manager.build_operational_graph(
    manager.graph
)

# 4. Calculăm ruta alternativă.
new_path, new_time = find_path(
    operational_graph,
    start,
    goal
)

print("Blocked edge:", blocked_edge)
print("Alternative route:", new_path)
print("Alternative time:", round(new_time, 4), "seconds")

print(
    "Original route blocked:",
    not operational_graph.has_edge(*blocked_edge)
)

print(
    "Alternative route found:",
    new_path is not None
)
