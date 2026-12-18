
from pathlib import Path
import sys

import geopandas as gpd
from shapely.ops import transform
from pyproj import Transformer

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from Database.Conn.conn_db import get_connection

INPUT = BASE_DIR / "Date_Brute" / "Zona_Studiu.gpkg"

transformer = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32634",
    always_xy=True
)


def project(geometry):
    return transform(transformer.transform, geometry)


def main():

    if not INPUT.exists():
        raise FileNotFoundError(
            f"Boundary file not found: {INPUT}"
        )

    admin = gpd.read_file(
        INPUT,
        layer="administrative_units"
    )

    area = gpd.read_file(
        INPUT,
        layer="study_area"
    )

    if admin.empty or area.empty:
        raise ValueError("Boundary GeoPackage contains empty layers.")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            for _, row in admin.iterrows():

                geom = project(row.geometry)

                cursor.execute("""
                    INSERT INTO administrative_units
                        (osm_id, name, geom)
                    VALUES (
                        %s,
                        %s,
                        ST_GeomFromText(%s, 32634)
                    )
                    ON CONFLICT (name)
                    DO UPDATE SET
                        osm_id = EXCLUDED.osm_id,
                        geom = EXCLUDED.geom;
                """, (
                    int(row.osm_id),
                    row["name"],
                    geom.wkt
                ))

            for _, row in area.iterrows():

                geom = project(row.geometry)

                cursor.execute("""
                    INSERT INTO study_area
                        (name, geom)
                    VALUES (
                        %s,
                        ST_GeomFromText(%s, 32634)
                    )
                    ON CONFLICT (name)
                    DO UPDATE SET
                        geom = EXCLUDED.geom;
                """, (
                    row["name"],
                    geom.wkt
                ))

    print("\n========== BOUNDARY IMPORT ==========")
    print(f"Administrative units processed: {len(admin)}")
    print(f"Study area processed: {len(area)}")
    print("Import completed successfully.")
    print("=====================================")


if __name__ == "__main__":
    main()
