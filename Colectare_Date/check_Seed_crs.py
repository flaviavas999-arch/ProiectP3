
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SEEDS_DIR = BASE_DIR / "Database" / "Seeds"

for filename in ["roads.geojson", "road_nodes.geojson"]:

    filepath = SEEDS_DIR / filename
    gdf = gpd.read_file(filepath)

    print(f"\n--- {filename} ---")
    print("CRS:", gdf.crs)
    print("First geometry:", gdf.geometry.iloc[0])
    print("Feature count:", len(gdf))
