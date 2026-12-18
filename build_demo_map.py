"""Generează o hartă HTML demonstrativă Timișoara, independentă de PyQt."""

import json
from pathlib import Path

import folium
import geopandas as gpd
from branca.element import Element
from folium.features import GeoJsonTooltip
from folium.plugins import Fullscreen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def read_layer(filename: str) -> dict:
    gdf = gpd.read_file(DATA / filename)
    if gdf.crs is not None:
        gdf = gdf.to_crs("EPSG:4326")
    return json.loads(gdf.to_json(drop_id=True))


def main() -> None:
    m = folium.Map(location=(45.7489, 21.2087), zoom_start=13, tiles="CartoDB positron", control_scale=True)

    roads = read_layer("demo_roads.geojson")
    folium.GeoJson(
        roads, name="Drumuri (date demo)",
        style_function=lambda f: {"color": "#8495aa", "weight": 4 if f["properties"].get("kind") == "Stradă principală" else 2, "opacity": .75},
        tooltip=GeoJsonTooltip(fields=["name", "kind"], aliases=["Denumire", "Categorie"]),
    ).add_to(m)

    risks = read_layer("demo_risk_zones.geojson")
    folium.GeoJson(
        risks, name="Zone de risc (date demo)",
        style_function=lambda f: {"color": "#e45b65" if f["properties"].get("risk") == "Ridicat" else "#e8a34a", "weight": 2, "fillOpacity": .23},
        tooltip=GeoJsonTooltip(fields=["name", "risk"], aliases=["Zonă", "Nivel risc"]),
    ).add_to(m)

    resource_group = folium.FeatureGroup(name="Resurse (demo)")
    colors = {"Spital": "green", "Pompieri": "red", "Ambulanță": "blue"}
    for feature in read_layer("demo_resources.geojson")["features"]:
        lon, lat = feature["geometry"]["coordinates"][:2]
        props = feature["properties"]
        folium.Marker(
            (lat, lon), tooltip=props["name"],
            popup=f"{props['kind']} · {props['status']}<br><i>Locație fictivă</i>",
            icon=folium.Icon(color=colors.get(props["kind"], "gray"), icon="info-sign"),
        ).add_to(resource_group)
    resource_group.add_to(m)

    block_group = folium.FeatureGroup(name="Blocaje (demo)")
    for feature in read_layer("demo_roadblocks.geojson")["features"]:
        lon, lat = feature["geometry"]["coordinates"][:2]
        props = feature["properties"]
        folium.CircleMarker((lat, lon), radius=8, color="#c63d52", fill=True, fill_color="#e45b65", tooltip=props["name"], popup=props["reason"]).add_to(block_group)
    block_group.add_to(m)

    incident_group = folium.FeatureGroup(name="Incidente (demo)")
    incidents = json.loads((DATA / "demo_incidents.json").read_text(encoding="utf-8"))
    for item in incidents:
        color = {"Ușoară": "green", "Medie": "orange", "Ridicată": "red"}.get(item["severity"], "blue")
        folium.CircleMarker(
            (item["latitude"], item["longitude"]), radius=9, color=color, fill=True, fill_color=color,
            tooltip=f"{item['id']} · {item['severity']}",
            popup=f"{item['incident_type']} · {item['location_name']}<br>{item['notes']}",
        ).add_to(incident_group)
    incident_group.add_to(m)

    route = read_layer("demo_route.geojson")
    folium.GeoJson(
        route, name="Rută demonstrativă",
        style_function=lambda f: {"color": "#1769d2", "weight": 6, "opacity": .9},
        tooltip="Traseu fictiv – nu este calculat pentru intervenție reală",
    ).add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)
    Fullscreen(position="topleft").add_to(m)
    m.get_root().html.add_child(Element(
        "<div style='position:fixed;bottom:15px;left:55px;z-index:9999;background:#fff;padding:6px 10px;border:1px solid #999;border-radius:4px;font:12px Arial'>DATE SINTETICE · HARTĂ DEMONSTRATIVĂ</div>"
    ))
    output = DATA / "harta_demo_timisoara.html"
    m.save(output)
    print(f"Hartă generată: {output}")


if __name__ == "__main__":
    main()
