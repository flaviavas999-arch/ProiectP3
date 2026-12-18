
from pathlib import Path
import sys
import json

from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from Database.Conn.conn_db import get_connection

INPUT_FILE = (
    PROJECT_DIR
    / "Database"
    / "Seeds"
    / "emergency_services.geojson"
)

# EPSG:4326 -> EPSG:32634
transformer = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32634",
    always_xy=True
)


def import_emergency_stations():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Emergency services file not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    if data.get("type") != "FeatureCollection":
        raise ValueError("Invalid GeoJSON: expected FeatureCollection.")

    if not isinstance(data.get("features"), list):
        raise ValueError("Invalid GeoJSON: missing features list.")

    imported = 0
    skipped = 0

    with get_connection() as connection:
        with connection.cursor() as cursor:

            for feature in data["features"]:

                properties = feature["properties"]

                # Convert GeoJSON geometry to Shapely
                geometry = shape(feature["geometry"])

                # Project geometry to EPSG:32634
                projected_geometry = transform(
                    transformer.transform,
                    geometry
                )

                cursor.execute("""
                    INSERT INTO emergency_stations (
                        osm_id,
                        name,
                        category,
                        address,
                        house_number,
                        city,
                        postcode,
                        operator,
                        total_crews,
                        available_crews,
                        geom
                    )
                    VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s,
                        0, 0,
                        ST_SetSRID(ST_GeomFromText(%s), 32634)
                    )
                    ON CONFLICT (osm_id) DO NOTHING;
                """, (
                    properties["osm_id"],
                    properties["name"],
                    properties["category"],
                    properties.get("address"),
                    properties.get("house_number"),
                    properties.get("city"),
                    properties.get("postcode"),
                    properties.get("operator"),
                    projected_geometry.wkt
                ))

                if cursor.rowcount == 1:
                    imported += 1
                else:
                    skipped += 1

    print("\n========== IMPORT REPORT ==========")
    print(f"Features processed: {len(data['features'])}")
    print(f"New records imported: {imported}")
    print(f"Existing records skipped: {skipped}")
    print("===================================")


if __name__ == "__main__":
    import_emergency_stations()
