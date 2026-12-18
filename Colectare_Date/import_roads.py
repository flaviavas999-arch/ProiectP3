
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


def validate_input_files():
    """Check that all required GeoJSON files exist."""

    for file_path in (NODES_FILE, ROADS_FILE):

        if not file_path.exists():
            raise FileNotFoundError(
                f"Required input file not found: {file_path}"
            )


def load_geodata(file_path, expected_geometry):
    """Load and validate a GeoJSON dataset."""

    data = gpd.read_file(file_path)

    if data.empty:
        raise ValueError(f"Dataset is empty: {file_path}")

    if data.crs is None:
        raise ValueError(f"Dataset has no CRS: {file_path}")

    if data.crs.to_epsg() != 32634:
        raise ValueError(
            f"Unexpected CRS in {file_path}: {data.crs}"
        )

    if data.geometry.isna().any():
        raise ValueError(
            f"Dataset contains missing geometries: {file_path}"
        )

    if data.geometry.is_empty.any():
        raise ValueError(
            f"Dataset contains empty geometries: {file_path}"
        )

    if not data.geometry.is_valid.all():
        raise ValueError(
            f"Dataset contains invalid geometries: {file_path}"
        )

    geometry_types = set(data.geometry.geom_type)

    if geometry_types != {expected_geometry}:
        raise ValueError(
            f"Unexpected geometry types in {file_path}: "
            f"{geometry_types}"
        )

    return data


# ============================================================
# NODE IMPORT
# ============================================================

def import_nodes(cursor):

    print("\nLoading road nodes...")

    nodes = load_geodata(
        NODES_FILE,
        "Point"
    )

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
        ON CONFLICT (node_id) DO NOTHING
        RETURNING node_id;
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

    inserted = 0

    for start in range(0, len(records), BATCH_SIZE):

        batch = records[start:start + BATCH_SIZE]

        cursor.executemany(sql, batch, returning=True)

        inserted += sum(
            1 for result in cursor.results()
            if result is not None
        )

        print(
            f"Nodes processed: "
            f"{min(start + BATCH_SIZE, len(records)):,}"
            f"/{len(records):,}"
        )

    return inserted, len(records)


# ============================================================
# ROAD IMPORT
# ============================================================

def import_roads(cursor):

    print("\nLoading road edges...")

    roads = load_geodata(
        ROADS_FILE,
        "LineString"
    )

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
        ON CONFLICT (u, v, key) DO NOTHING
        RETURNING u;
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

    inserted = 0

    for start in range(0, len(records), BATCH_SIZE):

        batch = records[start:start + BATCH_SIZE]

        cursor.executemany(sql, batch, returning=True)

        inserted += sum(
            1 for result in cursor.results()
            if result is not None
        )

        print(
            f"Roads processed: "
            f"{min(start + BATCH_SIZE, len(records)):,}"
            f"/{len(records):,}"
        )

    return inserted, len(records)


# ============================================================
# MAIN IMPORT
# ============================================================

def main():

    print("Starting road network import...")

    validate_input_files()

    with get_connection() as connection:

        with connection.cursor() as cursor:

            # Import nodes first to satisfy foreign keys.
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
    print(f"Nodes skipped: {nodes_processed - nodes_imported:,}")

    print(f"\nRoads processed: {roads_processed:,}")
    print(f"Roads inserted: {roads_imported:,}")
    print(f"Roads skipped: {roads_processed - roads_imported:,}")

    print("\nDatabase totals:")
    print(f"Road nodes: {total_nodes:,}")
    print(f"Road edges: {total_roads:,}")

    print("===================================")
    print("\nImport completed successfully.")


if __name__ == "__main__":
    main()
