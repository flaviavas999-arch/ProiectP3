
import osmnx as ox
from pathlib import Path
import networkx as nx

BASE_DIR = Path(__file__).resolve().parent.parent
GRAPH_FILE = BASE_DIR / "Date_Brute" / "Retea_Rutiera.graphml"

print("Loading road network...")
G = ox.load_graphml(GRAPH_FILE)

print("\n--- BASIC STATISTICS ---")
print(f"Nodes: {G.number_of_nodes():,}")
print(f"Edges: {G.number_of_edges():,}")
print(f"Directed: {G.is_directed()}")

print("\n--- CONNECTIVITY ---")
weak_components = list(nx.weakly_connected_components(G))
strong_components = list(nx.strongly_connected_components(G))

print(f"Weakly connected components: {len(weak_components)}")
print(f"Strongly connected components: {len(strong_components)}")

largest_weak = max(weak_components, key=len)
largest_strong = max(strong_components, key=len)

print(f"Largest weak component: {len(largest_weak):,} nodes")
print(f"Largest strong component: {len(largest_strong):,} nodes")

print("\n--- ISOLATED NODES ---")
isolated = list(nx.isolates(G))
print(f"Isolated nodes: {len(isolated):,}")

print("\n--- TOP 10 WEAK COMPONENTS ---")
for i, component in enumerate(
    sorted(weak_components, key=len, reverse=True)[:10],
    start=1
):
    print(f"{i}. {len(component):,} nodes")
