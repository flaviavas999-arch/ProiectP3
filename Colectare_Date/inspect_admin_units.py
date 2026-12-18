
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

GPKG = BASE_DIR / "Date_Brute" / "Zona_Studiu.gpkg"

admin = gpd.read_file(
    GPKG,
    layer="administrative_units"
)

print("--- ADMINISTRATIVE UNITS ---")

for _, row in admin.iterrows():
    print(f"\nName: {row['name']}")
    print(f"Requested name: {row['requested_name']}")
    print(f"OSM type: {row['osm_type']}")
    print(f"OSM ID: {row['osm_id']}")
    print(f"Geometry: {row.geometry.geom_type}")
    print(f"Valid: {row.geometry.is_valid}")

print("\n--- STUDY AREA ---")

study_area = gpd.read_file(
    GPKG,
    layer="study_area"
)

print(f"Features: {len(study_area)}")
print(f"CRS: {study_area.crs}")
print(f"Valid: {study_area.geometry.is_valid.all()}")
print(f"Area (degrees): {study_area.geometry.iloc[0].area}")
