
import geopandas as gpd
import pandas as pd

from pathlib import Path
import sys

# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_DIR))

from Database.Conn.conn_db import get_connection

SEEDS_DIR = PROJECT_DIR / "Database" / "Seeds"

NODES_FILE = SEEDS_DIR / "road_nodes.geojson"
ROADS_FILE = SEEDS_DIR / "roads.geojson"

TARGET_CRS = "EPSG:32634"
BATCH_SIZE = 1000


# ============================================================
# HELPERS
# ============================================================

def clean_value(value):
    """Convert missing values to None for PostgreSQL."""

    if value is None or pd.isna(value):
        return None

    return value


# ============================================================
# NODE IMPORT
# ============================================================

def import_nodes(cursor):

    print("\nLoading road nodes...")

    nodes = gpd.read_file(NODES_FILE)

    if str(nodes.crs).upper() != TARGET_CRS:
        raise ValueError(f"Unexpected node CRS: {nodes.crs}")

    imported = 0

    sql = """
        INSERT INTO road_nodes (
            node_id,
            street_count,
            node_type,
            geom
        )
        VALUES (
            %s, %s, %s,
            ST_GeomFromText(%s, 32634)
        )
        ON CONFLICT (node_id) DO NOTHING;
    """

    records = [
        (
            int(row.node_id),
            int(row.street_count),
            clean_value(row.node_type),
            row.geometry.wkt
        )
        for row in nodes.itertuples(index=False)
    ]

    for start in range(0, len(records), BATCH_SIZE):

        batch = records[start:start + BATCH_SIZE]

        cursor.executemany(sql, batch)

        print(
            f"Nodes processed: "
            f"{min(start + BATCH_SIZE, len(records)):,}"
            f"/{len(records):,}"
        )

    imported = cursor.rowcount

    return imported, len(records)


# ============================================================
# ROAD IMPORT
# ============================================================

def import_roads(cursor):

    print("\nLoading road edges...")

    roads = gpd.read_file(ROADS_FILE)

    if str(roads.crs).upper() != TARGET_CRS:
        raise ValueError(f"Unexpected road CRS: {roads.crs}")

    sql = """
        INSERT INTO roads (
            u,
            v,
            key,
            osm_id,
            highway,
            name,
            oneway,
            reversed,
            maxspeed_kmh,
            emergency_speed_kmh,
            length_m,
            travel_time_s,
            emergency_time_s,
            geom
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s,
            ST_GeomFromText(%s, 32634)
        )
        ON CONFLICT (u, v, key) DO NOTHING;
    """

    records = [
        (
            int(row.u),
            int(row.v),
            int(row.key),
            int(row.osm_id),
            str(row.highway),
            clean_value(row.name),
            bool(row.oneway),
            bool(row.reversed),
            float(row.maxspeed_kmh),
            float(row.emergency_speed_kmh),
            float(row.length_m),
            float(row.travel_time_s),
            float(row.emergency_time_s),
            row.geometry.wkt
        )
        for row in roads.itertuples(index=False)
    ]

    for start in range(0, len(records), BATCH_SIZE):

        batch = records[start:start + BATCH_SIZE]

        cursor.executemany(sql, batch)

        print(
            f"Roads processed: "
            f"{min(start + BATCH_SIZE, len(records)):,}"
            f"/{len(records):,}"
        )

    imported = cursor.rowcount

    return imported, len(records)


# ============================================================
# MAIN IMPORT
# ============================================================

def main():

    print("Starting road network import...")

    with get_connection() as connection:

        with connection.cursor() as cursor:

            # Import nodes first.
            nodes_imported, nodes_processed = import_nodes(cursor)

            # Import roads after nodes.
            roads_imported, roads_processed = import_roads(cursor)

            # Database counts.
            cursor.execute("SELECT COUNT(*) FROM road_nodes;")
            total_nodes = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM roads;")
            total_roads = cursor.fetchone()[0]

    print("\n========== IMPORT REPORT ==========")

    print(f"Nodes processed: {nodes_processed:,}")
    print(f"Nodes inserted: {nodes_imported:,}")

    print(f"\nRoads processed: {roads_processed:,}")
    print(f"Roads inserted: {roads_imported:,}")

    print("\nDatabase totals:")
    print(f"Road nodes: {total_nodes:,}")
    print(f"Road edges: {total_roads:,}")

    print("===================================")
    print("\nImport completed successfully.")


if __name__ == "__main__":
    main()
