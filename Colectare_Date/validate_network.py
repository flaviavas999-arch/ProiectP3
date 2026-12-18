
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SEEDS_DIR = BASE_DIR / "Database" / "Seeds"

roads = gpd.read_file(SEEDS_DIR / "roads.geojson")
nodes = gpd.read_file(SEEDS_DIR / "road_nodes.geojson")

# Collect all existing node IDs.
node_ids = set(nodes["node_id"])

# Find road endpoints missing from road_nodes.
missing_u = set(roads.loc[~roads["u"].isin(node_ids), "u"])
missing_v = set(roads.loc[~roads["v"].isin(node_ids), "v"])

missing_nodes = missing_u | missing_v

print("--- NETWORK INTEGRITY VALIDATION ---")

print(f"Road edges: {len(roads):,}")
print(f"Road nodes: {len(nodes):,}")

print(f"\nUnique node IDs: {len(node_ids):,}")
print(f"Missing start nodes: {len(missing_u):,}")
print(f"Missing end nodes: {len(missing_v):,}")
print(f"Total missing node IDs: {len(missing_nodes):,}")

print("\nDuplicate road edges:")
print(roads.duplicated(subset=["u", "v", "key"]).sum())

print("\nDuplicate node IDs:")
print(nodes["node_id"].duplicated().sum())

print("\n--- RESULT ---")

if not missing_nodes:
    print("SUCCESS: All road endpoints exist in road_nodes.")
else:
    print("WARNING: Some road endpoints are missing.")
    print("Examples:", list(missing_nodes)[:10])
