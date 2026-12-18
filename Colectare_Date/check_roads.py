
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
GPKG = BASE_DIR / "Date_Brute" / "Retea_Rutiera.gpkg"

print("Available layers:")
print(gpd.list_layers(GPKG))

for layer in ["nodes", "edges"]:
    gdf = gpd.read_file(GPKG, layer=layer)

    print(f"\n{layer.upper()}")
    print(f"Features: {len(gdf)}")
    print(f"CRS: {gdf.crs}")
    print(f"Geometry: {gdf.geometry.geom_type.value_counts().to_dict()}")
