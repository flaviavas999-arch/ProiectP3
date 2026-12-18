
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Date_Brute"

print("--- AVAILABLE GEOGRAPHIC FILES ---")

for file in DATA_DIR.glob("*"):
    if file.suffix.lower() in [".gpkg", ".geojson", ".shp"]:
        print(f"\nFile: {file.name}")

        try:
            if file.suffix.lower() == ".gpkg":
                import pyogrio
                layers = pyogrio.list_layers(file)

                for layer_name, geometry_type in layers:
                    print(f"  Layer: {layer_name} ({geometry_type})")

                    gdf = gpd.read_file(file, layer=layer_name)
                    print(f"  Features: {len(gdf)}")
                    print(f"  CRS: {gdf.crs}")
                    print(f"  Columns: {gdf.columns.tolist()}")

            else:
                gdf = gpd.read_file(file)
                print(f"  Features: {len(gdf)}")
                print(f"  CRS: {gdf.crs}")
                print(f"  Columns: {gdf.columns.tolist()}")

        except Exception as error:
            print(f"  Error: {error}")
