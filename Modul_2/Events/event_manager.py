
from dataclasses import dataclass
from typing import Optional


@dataclass
class RoadEvent:
    """
    Reprezintă un eveniment care afectează un segment rutier.
    """

    event_id: int
    event_type: str
    affected_edges: list
    speed_factor: float = 1.0
    time_penalty: float = 0.0
    description: Optional[str] = None
    active: bool = True


class EventManager:
    def __init__(self):
        self.events = {}
        self.next_event_id = 1

    def add_event(
        self,
        event_type,
        affected_edges,
        speed_factor=1.0,
        time_penalty=0.0,
        description=None
    ):
        """
        Adaugă un eveniment nou în sistem.
        """

        if event_type == "ROAD_CLOSURE":
            if speed_factor != 0:
                raise ValueError(
                    "ROAD_CLOSURE trebuie să aibă speed_factor = 0."
                )
        else:
            if not 0 < speed_factor <= 1:
                raise ValueError(
                    "Pentru celelalte evenimente, speed_factor trebuie să fie între 0 și 1."
                )

        if time_penalty < 0:
            raise ValueError(
                "time_penalty nu poate fi negativ."
            )

        event = RoadEvent(
            event_id=self.next_event_id,
            event_type=event_type,
            affected_edges=list(affected_edges),
            speed_factor=speed_factor,
            time_penalty=time_penalty,
            description=description
        )

        self.events[event.event_id] = event
        self.next_event_id += 1

        return event.event_id

    def remove_event(self, event_id):
        """
        Dezactivează un eveniment.
        """

        if event_id not in self.events:
            raise KeyError(f"Evenimentul {event_id} nu există.")

        self.events[event_id].active = False

    def get_active_events(self):
        """
        Returnează toate evenimentele active.
        """

        return [
            event
            for event in self.events.values()
            if event.active
        ]

    
    def build_operational_graph(self, base_graph):
        """
        Construiește graful operațional aplicând toate
        evenimentele active asupra muchiilor afectate.
        """

        operational_graph = base_graph.copy()

        # Grupăm evenimentele după muchia afectată.
        edge_events = {}

        for event in self.get_active_events():
            for edge in event.affected_edges:
                edge_events.setdefault(edge, []).append(event)

        for (u, v, key), events in edge_events.items():

            if not operational_graph.has_edge(u, v, key):
                continue

            # Dacă există un blocaj, eliminăm muchia.
            if any(event.event_type == "ROAD_CLOSURE" for event in events):
                operational_graph.remove_edge(u, v, key)
                continue

            # Cel mai restrictiv factor de viteză.
            speed_factor = min(
                event.speed_factor for event in events
            )

            # Adunăm penalizările fixe.
            total_time_penalty = sum(
                event.time_penalty for event in events
            )

            # Luăm timpul original, nu timpul deja modificat.
            original_time = base_graph[u][v][key]["emergency_time_s"]

            # Calculăm noul timp operațional.
            operational_graph[u][v][key]["emergency_time_s"] = (
                original_time / speed_factor + total_time_penalty
            )

        return operational_graph

