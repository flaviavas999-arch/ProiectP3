
import osmnx as ox
import geopandas as gpd
from pathlib import Path

# ==========================================
# CONFIGURARE
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "Date_Brute"

BOUNDARIES_FILE = RAW_DIR / "Zona_Studiu.gpkg"

ox.settings.use_cache = True
ox.settings.log_console = True
ox.settings.timeout = 180

# Unitati administrative care acopera zona de studiu
LOCALITIES = [
    "Timișoara, Timiș, Romania",
    "Ghiroda, Timiș, Romania",
    "Dumbrăvița, Timiș, Romania",
    "Giroc, Timiș, Romania",
    "Șag, Timiș, Romania",
    "Moșnița Nouă, Timiș, Romania",
    "Giarmata, Timiș, Romania",
    "Săcălaz, Timiș, Romania"
]


# ==========================================
# COLECTARE LIMITE ADMINISTRATIVE
# ==========================================

def collect_boundaries():

    boundaries = []

    print("\n========== BOUNDARY COLLECTION ==========\n")

    for locality in LOCALITIES:

        print(f"\nSearching: {locality}")

        try:
            gdf = ox.geocode_to_gdf(locality)

            if gdf.empty:
                raise ValueError("No boundary returned.")

            geometry = gdf.geometry.iloc[0]

            if geometry.is_empty or geometry.geom_type not in [
                "Polygon", "MultiPolygon"
            ]:
                raise ValueError("Invalid boundary geometry.")

            gdf["requested_name"] = locality

            boundaries.append(gdf)

            print(f"Found: {gdf.iloc[0].get('name', 'Unknown')}")
            print(f"OSM type: {gdf.iloc[0].get('osm_type', 'Unknown')}")
            print(f"OSM ID: {gdf.iloc[0].get('osm_id', 'Unknown')}")
            print(f"Geometry: {geometry.geom_type}")

        except Exception as error:
            print(f"\nERROR: Could not collect {locality}")
            print(error)
            raise RuntimeError(
                "Boundary collection incomplete. Stopping."
            ) from error

    # Combinam toate limitele intr-un singur GeoDataFrame
    all_boundaries = gpd.GeoDataFrame(
        gpd.pd.concat(boundaries, ignore_index=True),
        geometry="geometry",
        crs="EPSG:4326"
    )

    # Unim poligoanele
    study_area = all_boundaries.geometry.union_all()

    print("\n========== STUDY AREA REPORT ==========")
    print(f"Administrative units: {len(all_boundaries)}")
    print(f"Study area geometry: {study_area.geom_type}")
    print(f"Study area valid: {study_area.is_valid}")
    print(f"Study area bounds: {study_area.bounds}")
    print("=======================================\n")

    # Salvam limitele individuale si zona unificata
    all_boundaries.to_file(
        BOUNDARIES_FILE,
        layer="administrative_units",
        driver="GPKG"
    )

    study_gdf = gpd.GeoDataFrame(
        {"name": ["Study Area"]},
        geometry=[study_area],
        crs="EPSG:4326"
    )

    study_gdf.to_file(
        BOUNDARIES_FILE,
        layer="study_area",
        driver="GPKG"
    )

    print(f"Boundaries saved to: {BOUNDARIES_FILE}")


def collect_road_network():

    print("\n========== ROAD NETWORK DOWNLOAD ==========\n")

    # Citim poligonul zonei de studiu
    study_gdf = gpd.read_file(
        BOUNDARIES_FILE,
        layer="study_area"
    )

    study_area = study_gdf.geometry.union_all()

    # Descarcam graful rutier
    G = ox.graph_from_polygon(
        study_area,
        network_type="drive",
        simplify=False,
        retain_all=True
    )

    print("\n========== ROAD NETWORK REPORT ==========")
    print(f"Nodes: {len(G.nodes)}")
    print(f"Edges: {len(G.edges)}")
    print(f"CRS: {G.graph['crs']}")
    print(f"Strongly connected components: {len(list(__import__('networkx').strongly_connected_components(G)))}")
    print("=========================================")

    # Salvam graful brut
    graph_file = RAW_DIR / "Retea_Rutiera.graphml"

    ox.save_graphml(
        G,
        filepath=graph_file
    )

    # Convertim graful in GeoDataFrames
    nodes, edges = ox.graph_to_gdfs(G)

    gpkg_file = RAW_DIR / "Retea_Rutiera.gpkg"

    nodes.to_file(
        gpkg_file,
        layer="nodes",
        driver="GPKG"
    )

    edges.to_file(
        gpkg_file,
        layer="edges",
        driver="GPKG"
    )

    print(f"\nGraphML saved: {graph_file}")
    print(f"GeoPackage saved: {gpkg_file}")


if __name__ == "__main__":
    collect_boundaries()
    collect_road_network()


