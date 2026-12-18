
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

    admin = gpd.read_file(
        INPUT,
        layer="administrative_units"
    )

    area = gpd.read_file(
        INPUT,
        layer="study_area"
    )

    with get_connection() as connection:
        with connection.cursor() as cursor:

            for _, row in admin.iterrows():

                geom = project(row.geometry)

                cursor.execute("""
                    INSERT INTO administrative_units
                        (osm_id, name, geom)
                    VALUES (%s, %s, ST_GeomFromText(%s, 32634))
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
                    INSERT INTO study_area (name, geom)
                    VALUES (%s, ST_GeomFromText(%s, 32634))
                    ON CONFLICT DO NOTHING;
                """, (
                    row["name"],
                    geom.wkt
                ))

    print("Administrative units:", len(admin))
    print("Study area:", len(area))
    print("Import completed.")


if __name__ == "__main__":
    main()
