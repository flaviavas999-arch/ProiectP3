
import json
from pathlib import Path
import sys

import folium

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from Database.Conn.conn_db import get_connection

OUTPUT = BASE_DIR / "Harta_Demo.html"


def get_geojson(cursor, query):
    cursor.execute(query)

    features = []

    for row in cursor.fetchall():
        features.append(json.loads(row[0]))

    return {
        "type": "FeatureCollection",
        "features": features
    }


def main():

    print("Connecting to PostGIS...")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # Roads: simplify slightly for faster rendering.
            roads = get_geojson(cursor, """
                SELECT json_build_object(
                    'type', 'Feature',
                    'geometry', ST_AsGeoJSON(
                        ST_Transform(
                            ST_SimplifyPreserveTopology(geom, 5),
                            4326
                        )
                    )::json,
                    'properties', json_build_object(
                        'highway', highway,
                        'name', name
                    )
                )::text
                FROM roads;
            """)

            stations = get_geojson(cursor, """
                SELECT json_build_object(
                    'type', 'Feature',
                    'geometry', ST_AsGeoJSON(
                        ST_Transform(geom, 4326)
                    )::json,
                    'properties', json_build_object(
                        'name', name,
                        'category', category,
                        'city', city,
                        'available_crews', available_crews,
                        'total_crews', total_crews
                    )
                )::text
                FROM emergency_stations;
            """)

            infrastructure = get_geojson(cursor, """
                SELECT json_build_object(
                    'type', 'Feature',
                    'geometry', ST_AsGeoJSON(
                        ST_Transform(geom, 4326)
                    )::json,
                    'properties', json_build_object(
                        'name', name,
                        'category', category,
                        'subcategory', subcategory
                    )
                )::text
                FROM critical_infrastructure;
            """)

            boundaries = get_geojson(cursor, """
                SELECT json_build_object(
                    'type', 'Feature',
                    'geometry', ST_AsGeoJSON(
                        ST_Transform(geom, 4326)
                    )::json,
                    'properties', json_build_object(
                        'name', name
                    )
                )::text
                FROM administrative_units;
            """)

            study_area = get_geojson(cursor, """
                SELECT json_build_object(
                    'type', 'Feature',
                    'geometry', ST_AsGeoJSON(
                        ST_Transform(geom, 4326)
                    )::json,
                    'properties', json_build_object(
                        'name', name
                    )
                )::text
                FROM study_area;
            """)

    print("Creating map...")

    m = folium.Map(
        location=[45.75, 21.23],
        zoom_start=11,
        tiles="CartoDB positron"
    )

    # Study area
    folium.GeoJson(
        study_area,
        name="Study Area",
        style_function=lambda feature: {
            "color": "#555555",
            "weight": 3,
            "fillOpacity": 0
        }
    ).add_to(m)

    # Administrative boundaries
    folium.GeoJson(
        boundaries,
        name="Administrative Units",
        style_function=lambda feature: {
            "color": "#9875CF",
            "weight": 2,
            "fillColor": "#9875CF",
            "fillOpacity": 0.08
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["name"],
            aliases=["Locality:"]
        )
    ).add_to(m)

    # Road network
    folium.GeoJson(
        roads,
        name="Road Network",
        style_function=lambda feature: {
            "color": "#3984C6",
            "weight": 1.2,
            "opacity": 0.65
        },
        show=True
    ).add_to(m)

    # Critical infrastructure
    folium.GeoJson(
        infrastructure,
        name="Critical Infrastructure",
        style_function=lambda feature: {
            "color": "#D69B32",
            "weight": 2,
            "fillColor": "#D69B32",
            "fillOpacity": 0.45
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["name", "category", "subcategory"],
            aliases=["Name:", "Category:", "Subcategory:"],
            labels=True
        )
    ).add_to(m)

    # Emergency stations
    station_colors = {
        "SAJ": "blue",
        "ISU": "red",
        "HOSPITAL": "green"
    }

    for feature in stations["features"]:

        coordinates = feature["geometry"]["coordinates"]
        properties = feature["properties"]

        lon, lat = coordinates

        category = properties["category"]
        color = station_colors.get(category, "gray")

        popup_text = f"""
        <b>{properties['name']}</b><br>
        Category: {category}<br>
        City: {properties['city']}<br>
        Crews: {properties['available_crews']}/
        {properties['total_crews']}
        """

        folium.CircleMarker(
            location=[lat, lon],
            radius=7,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.9,
            popup=folium.Popup(popup_text, max_width=250),
            tooltip=f"{properties['name']} ({category})"
        ).add_to(
            station_layer := station_layers.setdefault(
                category,
                folium.FeatureGroup(name=f"Stations: {category}")
            )
        )

    for layer in station_layers.values():
        layer.add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)

    m.save(OUTPUT)

    print("\nMap generated successfully!")
    print(OUTPUT)


if __name__ == "__main__":
    station_layers = {}
    main()
