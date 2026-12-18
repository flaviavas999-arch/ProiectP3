
import geopandas as gpd
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "Date_Brute" / "Retea_Rutiera.gpkg"
OUTPUT_DIR = BASE_DIR / "Database" / "Seeds"
OUTPUT_FILE = OUTPUT_DIR / "road_nodes.geojson"

INPUT_LAYER = "nodes"
TARGET_CRS = "EPSG:32634"


# ============================================================
# NODE TYPE MAPPING
# ============================================================

NODE_TYPES = {
    "traffic_signals": "TRAFFIC_SIGNALS",
    "give_way": "GIVE_WAY",
    "stop": "STOP",
    "crossing": "CROSSING",
    "mini_roundabout": "MINI_ROUNDABOUT",
    "turning_circle": "TURNING_CIRCLE",
    "turning_loop": "TURNING_LOOP",
}


# ============================================================
# MAIN PROCESSING
# ============================================================

def main():

    print("Loading road nodes...")

    nodes = gpd.read_file(
        INPUT_FILE,
        layer=INPUT_LAYER
    )

    print(f"Loaded nodes: {len(nodes):,}")

    # Keep only the required attributes.
    nodes = nodes[
        [
            "osmid",
            "street_count",
            "highway",
            "geometry",
        ]
    ].copy()

    print("Normalizing node types...")

    nodes["node_type"] = nodes["highway"].map(NODE_TYPES)

    # Rename OSMnx identifier.
    nodes = nodes.rename(
        columns={
            "osmid": "node_id",
        }
    )

    # Remove the original OSM highway attribute.
    nodes = nodes.drop(
        columns=["highway"]
    )

    print("Projecting geometries...")

    nodes = nodes.to_crs(TARGET_CRS)

    # Ensure output directory exists.
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Saving processed nodes...")

    nodes.to_file(
        OUTPUT_FILE,
        driver="GeoJSON"
    )

    # ========================================================
    # VALIDATION REPORT
    # ========================================================

    print("\n--- PROCESSING REPORT ---")

    print(f"Total nodes: {len(nodes):,}")
    print(f"CRS: {nodes.crs}")

    print("\nNode type distribution:")
    print(nodes["node_type"].value_counts(dropna=False))

    print("\nGeometry types:")
    print(nodes.geom_type.value_counts())

    print("\nMissing values:")
    print(nodes.isna().sum())

    print("\nDuplicate node IDs:")
    print(nodes["node_id"].duplicated().sum())

    print("\nInvalid geometries:")
    print((~nodes.is_valid).sum())

    print("\nOutput:")
    print(OUTPUT_FILE)

    print("\nProcessing completed successfully.")


if __name__ == "__main__":
    main()
