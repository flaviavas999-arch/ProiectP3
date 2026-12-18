
from pathlib import Path
import sys
import json
import numpy as np
from shapely.geometry import shape
from shapely import transform as shapely_transform
from pyproj import Transformer


# ==================================================
# PROJECT PATHS
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_DIR
    / "Database"
    / "Seeds"
    / "critical_infrastructure.geojson"
)

sys.path.insert(0, str(PROJECT_DIR))

from Database.Conn.conn_db import get_connection


# ==================================================
# COORDINATE TRANSFORMATION
# ==================================================

transformer = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32634",
    always_xy=True
)


def project_geometry(geometry):

    return shapely_transform(
        geometry,
        lambda coordinates: np.column_stack(
            transformer.transform(
                coordinates[:, 0],
                coordinates[:, 1]
            )
        ),
        include_z=False
    )
def test_projection():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    feature = data["features"][0]

    geometry = shape(feature["geometry"])
    projected = project_geometry(geometry)

    print("Original geometry:", geometry.geom_type)
    print("Projected geometry:", projected.geom_type)
    print("Original bounds:", geometry.bounds)
    print("Projected bounds:", projected.bounds)

    print("Projection test successful!")

# ==================================================
# IMPORT FUNCTION
# ==================================================

def import_critical_infrastructure():

    if not INPUT_FILE.exists():
        print(f"Input file not found: {INPUT_FILE}")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    features = data.get("features", [])

    imported = 0
    skipped = 0
    failed = 0

    geometry_counts = {}
    category_counts = {}

    with get_connection() as connection:

        with connection.cursor() as cursor:

            for index, feature in enumerate(features, start=1):

                try:

                    properties = feature["properties"]

                    # Convert GeoJSON geometry to Shapely
                    geometry = shape(feature["geometry"])

                    if geometry.is_empty or not geometry.is_valid:
                        raise ValueError("Invalid or empty geometry")

                    # Transform EPSG:4326 -> EPSG:32634
                    projected_geometry = project_geometry(geometry)

                    if projected_geometry.is_empty:
                        raise ValueError("Projected geometry is empty")

                    if not projected_geometry.is_valid:
                        raise ValueError("Projected geometry is invalid")

                    # Geometry type
                    geometry_type = projected_geometry.geom_type

                    # Insert into PostGIS
                    cursor.execute("""
                        INSERT INTO critical_infrastructure (
                            osm_id,
                            name,
                            category,
                            subcategory,
                            operator,
                            address,
                            city,
                            postcode,
                            geom
                        )
                        VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s,
                            ST_SetSRID(ST_GeomFromText(%s), 32634)
                        )
                        ON CONFLICT (osm_id) DO NOTHING;
                    """, (
                        properties["osm_id"],
                        properties["name"],
                        properties["category"],
                        properties["subcategory"],
                        properties.get("operator"),
                        properties.get("address"),
                        properties.get("city"),
                        properties.get("postcode"),
                        projected_geometry.wkt
                    ))

                    if cursor.rowcount == 1:

                        imported += 1

                        geometry_counts[geometry_type] = (
                            geometry_counts.get(geometry_type, 0) + 1
                        )

                        category = properties["category"]

                        category_counts[category] = (
                            category_counts.get(category, 0) + 1
                        )

                    else:
                        skipped += 1

                except Exception as error:

                    failed += 1

                    print(
                        f"Feature {index} failed: {error}"
                    )

    # ==================================================
    # IMPORT REPORT
    # ==================================================

    print("\n========== IMPORT REPORT ==========")

    print(f"Features processed: {len(features)}")
    print(f"New records imported: {imported}")
    print(f"Existing records skipped: {skipped}")
    print(f"Failed records: {failed}")

    print("\nGeometry distribution:")

    for geometry_type, count in sorted(geometry_counts.items()):
        print(f"{geometry_type}: {count}")

    print("\nCategory distribution:")

    for category, count in sorted(category_counts.items()):
        print(f"{category}: {count}")

    print("===================================")


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":
    test_projection()
    import_critical_infrastructure()
