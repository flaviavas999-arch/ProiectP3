
import math

from Modul_2.Graph.graph_manager import GraphManager
from Modul_2.Events.event_manager import EventManager
from Modul_2.Routing.astar import find_path

# 1. Încărcăm graful de bază.
graph_manager = GraphManager()
graph_manager.load_nodes()
graph_manager.load_edges()

base_graph = graph_manager.graph

# 2. Alegem o muchie existentă.
edge = (16576141, 13827389851, 0)

u, v, key = edge

original_time = base_graph[u][v][key]["emergency_time_s"]

print("\n--- TEST EVENT MANAGER ---")
print(f"Timp original: {original_time:.4f} secunde")

# 3. Creăm un eveniment cu viteză redusă și penalizare fixă.
event_manager = EventManager()

event_id = event_manager.add_event(
    event_type="ROAD_WORK",
    affected_edges=[edge],
    speed_factor=0.5,
    time_penalty=5.0,
    description="Lucrări rutiere"
)

# 4. Construim graful operațional.
operational_graph = event_manager.build_operational_graph(base_graph)

operational_time = operational_graph[u][v][key]["emergency_time_s"]

expected_time = original_time / 0.5 + 5.0

print(f"Timp operațional: {operational_time:.4f} secunde")
print(f"Timp așteptat: {expected_time:.4f} secunde")

assert math.isclose(
    operational_time,
    expected_time,
    rel_tol=1e-9
)

print("TEST 1 PASSED: Penalizarea și reducerea vitezei sunt aplicate corect.")

# 5. Verificăm că graful original nu a fost modificat.
assert math.isclose(
    base_graph[u][v][key]["emergency_time_s"],
    original_time,
    rel_tol=1e-9
)

print("TEST 2 PASSED: Graful original a rămas nemodificat.")

# 6. Dezactivăm evenimentul.
event_manager.remove_event(event_id)

# 7. Reconstruim graful operațional.
restored_graph = event_manager.build_operational_graph(base_graph)

restored_time = restored_graph[u][v][key]["emergency_time_s"]

assert math.isclose(
    restored_time,
    original_time,
    rel_tol=1e-9
)

print("TEST 3 PASSED: Dezactivarea evenimentului restaurează timpul original.")

print("\nToate testele au trecut!")

# 8. Testăm două evenimente active simultan.
print("\n--- TEST EVENIMENTE SUPRAPUSE ---")

overlap_manager = EventManager()

# Primul eveniment: viteză redusă la 50%, +3 secunde.
event_a = overlap_manager.add_event(
    event_type="ROAD_WORK",
    affected_edges=[edge],
    speed_factor=0.5,
    time_penalty=3.0,
    description="Lucrări rutiere"
)

# Al doilea eveniment: viteză redusă la 70%, +4 secunde.
event_b = overlap_manager.add_event(
    event_type="ACCIDENT",
    affected_edges=[edge],
    speed_factor=0.7,
    time_penalty=4.0,
    description="Accident rutier"
)

# Construim graful cu ambele evenimente.
overlap_graph = overlap_manager.build_operational_graph(base_graph)

overlap_time = overlap_graph[u][v][key]["emergency_time_s"]

# Factorul cel mai restrictiv este 0.5.
# Penalizările fixe se adună: 3 + 4 = 7.
expected_overlap = original_time / 0.5 + 7.0

print(f"Timp cu ambele evenimente: {overlap_time:.4f} secunde")
print(f"Timp așteptat: {expected_overlap:.4f} secunde")

assert math.isclose(overlap_time, expected_overlap, rel_tol=1e-9)

print("TEST 4 PASSED: Evenimentele suprapuse sunt combinate corect.")

# 9. Dezactivăm primul eveniment.
overlap_manager.remove_event(event_a)

updated_graph = overlap_manager.build_operational_graph(base_graph)

updated_time = updated_graph[u][v][key]["emergency_time_s"]

# Rămâne doar al doilea eveniment: factor 0.7 și +4 secunde.
expected_updated = original_time / 0.7 + 4.0

print(f"Timp după dezactivarea primului eveniment: {updated_time:.4f} secunde")
print(f"Timp așteptat: {expected_updated:.4f} secunde")

assert math.isclose(updated_time, expected_updated, rel_tol=1e-9)

print("TEST 5 PASSED: Dezactivarea unui eveniment păstrează efectul celuilalt.")

print("\nToate testele pentru evenimente suprapuse au trecut!")

# 10. Testăm integrarea A* cu EventManager.
print("\n--- TEST INTEGRARE A* + EVENT MANAGER ---")

start_node = 16576141
goal_node = 16576142

# Calculăm ruta inițială, fără evenimente.
initial_path, initial_cost = find_path(
    base_graph,
    start_node,
    goal_node
)

print(f"Ruta inițială: {initial_path}")
print(f"Timp inițial: {initial_cost:.4f} secunde")

assert initial_path is not None
assert len(initial_path) > 1

print("TEST 6 PASSED: Ruta inițială a fost calculată.")

# 11. Blocăm prima muchie a rutei inițiale.
blocked_edge = (
    initial_path[0],
    initial_path[1],
    0
)

routing_event_manager = EventManager()

routing_event_manager.add_event(
    event_type="ROAD_CLOSURE",
    affected_edges=[blocked_edge],
    speed_factor=0,
    description="Blocaj pe ruta inițială"
)

# Construim graful operațional.
blocked_graph = routing_event_manager.build_operational_graph(
    base_graph
)

# Verificăm eliminarea muchiei.
assert not blocked_graph.has_edge(*blocked_edge)

# Verificăm că graful original păstrează muchia.
assert base_graph.has_edge(*blocked_edge)

print("TEST 7 PASSED: Muchia a fost blocată doar în graful operațional.")

# 12. Calculăm ruta alternativă folosind A*.
alternative_path, alternative_cost = find_path(
    blocked_graph,
    start_node,
    goal_node
)

print("\n--- RUTA ALTERNATIVĂ ---")
print(f"Ruta alternativă: {alternative_path}")
print(f"Timp alternativ: {alternative_cost:.4f} secunde")

# Verificăm existența unei rute alternative.
assert alternative_path is not None

# Verificăm că ruta nu mai conține muchia blocată.
assert not any(
    alternative_path[i] == blocked_edge[0]
    and alternative_path[i + 1] == blocked_edge[1]
    for i in range(len(alternative_path) - 1)
)

# Verificăm că ruta alternativă este diferită.
assert alternative_path != initial_path

print("TEST 8 PASSED: A* a găsit o rută alternativă.")
print("\nToate testele de integrare au trecut!")
