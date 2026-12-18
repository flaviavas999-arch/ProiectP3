
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
GPKG = BASE_DIR / "Date_Brute" / "Retea_Rutiera.gpkg"

nodes = gpd.read_file(GPKG, layer="nodes")

print("--- COLUMNS ---")
print(nodes.columns.tolist())

print("\n--- DATA TYPES ---")
print(nodes.dtypes)

for column in ["highway", "street_count", "ref", "junction"]:
    print(f"\n--- {column.upper()} ---")

    if column in nodes.columns:
        print(nodes[column].value_counts(dropna=False).head(30))
    else:
        print("Column missing")

print("\n--- SAMPLE NODES ---")
print(nodes.head(10).to_string())
