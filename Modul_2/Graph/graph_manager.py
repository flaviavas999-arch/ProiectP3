
import networkx as nx

from Database.Conn.conn_db import get_connection


class GraphManager:

    def __init__(self):
        self.graph = nx.MultiDiGraph()

    def load_nodes(self):

        query = """
            SELECT
                node_id,
                street_count,
                node_type,
                ST_X(geom) AS x,
                ST_Y(geom) AS y
            FROM road_nodes;
        """

        with get_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute(query)
                nodes = cursor.fetchall()

        for node in nodes:

            node_id, street_count, node_type, x, y = node

            self.graph.add_node(
                node_id,
                street_count=street_count,
                node_type=node_type,
                x=x,
                y=y
            )

        print(f"Loaded {self.graph.number_of_nodes()} nodes.")
    
    def load_edges(self):

        query = """
            SELECT
                u,
                v,
                key,
                osm_id,
                highway,
                name,
                oneway,
                reversed,
                length_m,
                travel_time_s,
                emergency_time_s,
                ST_AsText(geom) AS geometry
            FROM roads;
        """

        with get_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute(query)
                edges = cursor.fetchall()

        for edge in edges:

            (
                u, v, key,
                osm_id, highway, name,
                oneway, reversed,
                length_m, travel_time_s,
                emergency_time_s, geometry
            ) = edge

            self.graph.add_edge(
                u,
                v,
                key=key,
                osm_id=osm_id,
                highway=highway,
                name=name,
                oneway=oneway,
                reversed=reversed,
                length_m=length_m,
                travel_time_s=travel_time_s,
                emergency_time_s=emergency_time_s,
                geometry=geometry
            )

        print(f"Loaded {self.graph.number_of_edges()} edges.")

