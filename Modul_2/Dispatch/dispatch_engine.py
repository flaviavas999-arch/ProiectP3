from dataclasses import dataclass, field
from Modul_2.Routing.astar import find_path
from Modul_2.Events.event_manager import EventManager
from Database.Conn.conn_db import get_connection
@dataclass
class Incident:
    incident_id: int
    node_id: int
    severity: str
    required_crews: dict
@dataclass
class CrewAssignment:
    station_id: int
    station_name: str
    category: str
    incident_id: int
    start_node: int
    destination_node: int
    route: list
    travel_time_s: float
@dataclass
class DispatchResult:
    incident_id: int
    assignments: list = field(default_factory=list)
    shortages: dict = field(default_factory=dict)
    fully_covered: bool = False
from Modul_2.Routing.astar import find_path
from Modul_2.Events.event_manager import EventManager


class DispatchEngine:
    def __init__(self, graph_manager, event_manager=None):
        self.graph_manager = graph_manager
        self.event_manager = event_manager or EventManager()
    def get_operational_graph(self):
        """
         Returnează graful rutier actualizat cu evenimentele active.
        """

        base_graph = self.graph_manager.graph

        return self.event_manager.build_operational_graph(
         base_graph
        )
    def get_available_stations(self, category):
        """
         Returnează stațiile dintr-o categorie care au
        echipaje disponibile și cel mai apropiat nod rutier.
        """

        if category not in ("SAJ", "ISU", "HOSPITAL"):
            raise ValueError(
                "Categoria trebuie să fie SAJ, ISU sau HOSPITAL."
            )
        query = """
            SELECT
                es.id,
                es.name,
                es.category,
                es.available_crews,
                nearest.node_id
            FROM emergency_stations AS es
            CROSS JOIN LATERAL (
                SELECT node_id
                FROM road_nodes
                ORDER BY road_nodes.geom <-> es.geom
                LIMIT 1
            ) AS nearest
            WHERE es.category = %s
            AND es.available_crews > 0;
        """

        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, (category,))
                stations = cursor.fetchall()

        return [
            {
                "station_id": station[0],
                "name": station[1],
                "category": station[2],
                "available_crews": station[3],
                "node_id": station[4]
            }
            for station in stations
        ]
    
    def rank_stations_by_travel_time(self, destination_node, category):
        """
        Calculează rutele de la toate stațiile disponibile
        dintr-o categorie și le sortează după timpul de intervenție.
        """

        operational_graph = self.get_operational_graph()

        stations = self.get_available_stations(category)

        ranked_stations = []

        for station in stations:
            start_node = station["node_id"]

            try:
                route, travel_time = find_path(
                    operational_graph,
                    start_node,
                    destination_node
                )
            except ValueError:
                continue

            if route is None:
                continue

            ranked_stations.append({
                **station,
                "route": route,
                "travel_time_s": travel_time
            })

        ranked_stations.sort(
            key=lambda station: station["travel_time_s"]
        )

        return ranked_stations

    def plan_dispatch(self, incident):
        """
        Planifică alocarea echipajelor pentru un incident,
        fără să modifice disponibilitatea din baza de date.
        """

        result = DispatchResult(
            incident_id=incident.incident_id
        )

        for category, required_count in incident.required_crews.items():

            if category not in ("SAJ", "ISU", "HOSPITAL"):
                raise ValueError(f"Categorie invalidă: {category}")

            if not isinstance(required_count, int) or required_count < 0:
                raise ValueError(
                    f"Necesar invalid pentru categoria {category}."
                )

            if required_count == 0:
                result.shortages[category] = 0
                continue

            ranked_stations = self.rank_stations_by_travel_time(
                incident.node_id,
                category
            )

            remaining = required_count

            for station in ranked_stations:
                if remaining == 0:
                    break

                crews_to_assign = min(
                    station["available_crews"],
                    remaining
                )

                for _ in range(crews_to_assign):
                    assignment = CrewAssignment(
                        station_id=station["station_id"],
                        station_name=station["name"],
                        category=category,
                        incident_id=incident.incident_id,
                        start_node=station["node_id"],
                        destination_node=incident.node_id,
                        route=station["route"],
                        travel_time_s=station["travel_time_s"]
                    )

                    result.assignments.append(assignment)

                remaining -= crews_to_assign

            result.shortages[category] = remaining

        result.fully_covered = all(
            shortage == 0
            for shortage in result.shortages.values()
        )

        return result

