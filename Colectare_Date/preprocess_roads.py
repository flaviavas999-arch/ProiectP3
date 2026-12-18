
import geopandas as gpd
import pandas as pd
import numpy as np

from pathlib import Path
from pyproj import Transformer


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "Date_Brute" / "Retea_Rutiera.gpkg"
OUTPUT_DIR = BASE_DIR / "Database" / "Seeds"
OUTPUT_FILE = OUTPUT_DIR / "roads.geojson"

INPUT_LAYER = "edges"

TARGET_CRS = "EPSG:32634"

# Emergency vehicles receive a +20 km/h speed bonus.
EMERGENCY_SPEED_BONUS = 20


# ============================================================
# DEFAULT SPEEDS BY ROAD TYPE
# ============================================================

DEFAULT_SPEEDS = {
    "residential": 50,
    "living_street": 20,
    "unclassified": 50,

    "tertiary": 50,
    "tertiary_link": 50,

    "secondary": 50,
    "secondary_link": 50,

    "primary": 50,
    "primary_link": 50,

    "trunk": 100,
    "trunk_link": 100,

    "motorway": 130,
    "motorway_link": 130,
}


# ============================================================
# ROMANIAN OSM SPEED VALUES
# ============================================================

ROMANIAN_SPEEDS = {
    "RO:urban": 50,
    "RO:rural": 90,
    "RO:trunk": 100,
}


# ============================================================
# SPEED NORMALIZATION
# ============================================================

def normalize_speed(raw_speed, highway):
    """
    Converts OSM maxspeed values into numeric km/h.

    Explicit numeric values take priority.
    Romanian OSM speed codes are also supported.
    Missing values use a highway-based simulation default.
    """

    if raw_speed is not None and not pd.isna(raw_speed):

        values = str(raw_speed).split(";")

        parsed_speeds = []

        for value in values:
            value = value.strip()

            if value in ROMANIAN_SPEEDS:
                parsed_speeds.append(ROMANIAN_SPEEDS[value])
                continue

            # Handle numeric values, optionally expressed in mph.
            try:
                if value.lower().endswith("mph"):
                    speed = float(value[:-3].strip()) * 1.609344
                else:
                    speed = float(value)

                if speed > 0:
                    parsed_speeds.append(speed)

            except ValueError:
                continue

        if parsed_speeds:
            return max(parsed_speeds)

    # Fallback based on road classification.
    if isinstance(highway, list):
        speeds = [
            DEFAULT_SPEEDS[value]
            for value in highway
            if value in DEFAULT_SPEEDS
        ]

        if speeds:
            return max(speeds)

    return DEFAULT_SPEEDS.get(highway, 50)


# ============================================================
# GEOMETRY AND LENGTH PROCESSING
# ============================================================

def calculate_length(geometry):
    """
    Geometry is already projected in EPSG:32634.
    Length is therefore returned in meters.
    """

    if geometry is None or geometry.is_empty:
        return None

    return geometry.length


# ============================================================
# MAIN PROCESSING
# ============================================================

def main():

    print("Loading road network...")

    roads = gpd.read_file(
        INPUT_FILE,
        layer=INPUT_LAYER
    )

    print(f"Loaded edges: {len(roads):,}")

    # Keep only the attributes needed by the simulation.
    roads = roads[
        [
            "u",
            "v",
            "key",
            "osmid",
            "highway",
            "name",
            "oneway",
            "reversed",
            "maxspeed",
            "geometry",
        ]
    ].copy()

    print("Projecting geometries...")

    roads = roads.to_crs(TARGET_CRS)

    print("Normalizing speed limits...")

    roads["maxspeed_kmh"] = roads.apply(
        lambda row: normalize_speed(
            row["maxspeed"],
            row["highway"]
        ),
        axis=1
    )

    roads["emergency_speed_kmh"] = (
        roads["maxspeed_kmh"] + EMERGENCY_SPEED_BONUS
    )

    print("Calculating edge lengths...")

    roads["length_m"] = roads.geometry.length

    print("Calculating travel times...")

    roads["travel_time_s"] = (
        roads["length_m"] * 3.6 / roads["maxspeed_kmh"]
    )

    roads["emergency_time_s"] = (
        roads["length_m"] * 3.6 / roads["emergency_speed_kmh"]
    )

    # Rename OSMnx attributes to database-friendly names.
    roads = roads.rename(
        columns={
            "osmid": "osm_id",
            "geometry": "geom",
        }
    )

    roads = gpd.GeoDataFrame(
        roads,
        geometry="geom",
        crs=TARGET_CRS
    )

    # Remove the original unnormalized OSM speed field.
    roads = roads.drop(columns=["maxspeed"])

    # Ensure output directory exists.
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Saving processed roads...")

    roads.to_file(
        OUTPUT_FILE,
        driver="GeoJSON"
    )

    # ========================================================
    # VALIDATION REPORT
    # ========================================================

    print("\n--- PROCESSING REPORT ---")

    print(f"Total edges: {len(roads):,}")
    print(f"CRS: {roads.crs}")

    print("\nGeometry types:")
    print(roads.geom_type.value_counts())

    print("\nSpeed statistics:")
    print(roads["maxspeed_kmh"].describe())

    print("\nEmergency speed statistics:")
    print(roads["emergency_speed_kmh"].describe())

    print("\nLength statistics (meters):")
    print(roads["length_m"].describe())

    print("\nTravel time statistics (seconds):")
    print(roads["travel_time_s"].describe())

    print("\nMissing values:")
    print(roads.isna().sum())

    print("\nInvalid geometries:")
    print((~roads.is_valid).sum())

    print("\nOutput:")
    print(OUTPUT_FILE)

    print("\nProcessing completed successfully.")


if __name__ == "__main__":
    main()
