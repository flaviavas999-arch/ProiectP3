
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
GPKG = BASE_DIR / "Date_Brute" / "Retea_Rutiera.gpkg"

edges = gpd.read_file(GPKG, layer="edges")

print("--- AVAILABLE COLUMNS ---")
print(edges.columns.tolist())

for column in ["highway", "maxspeed", "oneway", "name"]:
    print(f"\n--- {column.upper()} ---")
    if column in edges.columns:
        print(edges[column].value_counts(dropna=False).head(30))
    else:
        print("Column missing")

print("\n--- DATA TYPES ---")
print(edges.dtypes)
