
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
    """
    Transform geometry from EPSG:4326 to EPSG:32634.
    """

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


# ==================================================
# PROJECTION TEST
# ==================================================

def test_projection():
    """
    Test coordinate transformation using the first
    feature from the input GeoJSON.
    """

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not data.get("features"):
        raise ValueError("GeoJSON contains no features.")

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
    """
    Import critical infrastructure into PostGIS.

    Existing OSM objects are skipped.
    Any invalid feature or SQL error aborts the
    transaction, preventing partial imports.
    """

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Critical infrastructure file not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Validate GeoJSON structure
    if data.get("type") != "FeatureCollection":
        raise ValueError(
            "Invalid GeoJSON: expected FeatureCollection."
        )

    features = data.get("features")

    if not isinstance(features, list) or not features:
        raise ValueError(
            "GeoJSON contains no features."
        )

    imported = 0
    skipped = 0

    geometry_counts = {}
    category_counts = {}

    # Database transaction
    with get_connection() as connection:

        with connection.cursor() as cursor:

            for index, feature in enumerate(features, start=1):

                properties = feature["properties"]

                # Validate required properties
                required_fields = (
                    "osm_id",
                    "name",
                    "category"
                )

                for field in required_fields:
                    if not properties.get(field):
                        raise ValueError(
                            f"Feature {index}: missing required property '{field}'."
                        )

                if feature.get("geometry") is None:
                    raise ValueError(
                        f"Feature {index}: missing geometry."
                    )

                # Convert GeoJSON geometry to Shapely
                geometry = shape(feature["geometry"])

                if geometry.is_empty or not geometry.is_valid:
                    raise ValueError(
                        f"Feature {index}: invalid or empty geometry."
                    )

                # Transform EPSG:4326 -> EPSG:32634
                projected_geometry = project_geometry(geometry)

                if (
                    projected_geometry.is_empty
                    or not projected_geometry.is_valid
                ):
                    raise ValueError(
                        f"Feature {index}: invalid projected geometry."
                    )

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
                    str(properties["osm_id"]),
                    properties["name"],
                    properties["category"],
                    properties.get("subcategory"),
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

    # ==================================================
    # IMPORT REPORT
    # ==================================================

    print("\n========== IMPORT REPORT ==========")

    print(f"Features processed: {len(features)}")
    print(f"New records imported: {imported}")
    print(f"Existing records skipped: {skipped}")
    print("Failed records: 0")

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
    import_critical_infrastructure()
