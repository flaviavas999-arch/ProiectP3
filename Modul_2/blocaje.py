"""Importa strazile din OsmnX"""
from ast import Return

import osmnx as ox
def import_streets(Path):
    places = [
    "Timisoara, Romania",
]
    print("Downloading roads...")
    Strazi = ox.graph_from_place(places, network_type='drive')
    try:
        ox.save_graph_geopackage(Strazi, Path)
    except Exception as e:
        print(f"Error occurred while saving the graph: {e}")
    print("Download complete!")

def load_streets(path):
    nodes = gpd.read_file(path, layer="nodes").set_index("osmid")
    edges = gpd.read_file(path, layer="edges").set_index(["u", "v", "key"])
    return ox.graph_from_gdfs(nodes, edges)

def Preprocess_Strazi(Path):
    print("Preprocessing roads...")

    try:
        # Load original graph
        Strazi = load_streets(Path)

        # Project graph to metric CRS
        Strazi = ox.project_graph(Strazi, to_crs="EPSG:32634")

        # Convert graph to GeoDataFrames
        nodes, edges = ox.graph_to_gdfs(Strazi)

        # Select required node attributes
        nodes = nodes[[
            "geometry"
        ]]

        # Select required edge attributes
        edge_columns = [
            "name",
            "highway",
            "length",
            "speed_kph",
            "geometry"
        ]

        # Keep only columns that actually exist
        edges = edges[
            [col for col in edge_columns if col in edges.columns]
        ]

        # Reconstruct graph
        Strazi = ox.graph_from_gdfs(nodes, edges)

        # Save processed graph
        ox.save_graph_geopackage(Strazi, Path)

    except Exception as e:
        print(f"Error occurred while preprocessing the graph: {e}")

    print("Preprocessing complete!")

import geopandas as gpd
import osmnx as ox

#REDO processing from scratch