
import heapq
import math

from Modul_2.Routing.routing_config import get_node_penalty


def heuristic(graph, node, goal, min_seconds_per_meter):
    """Estimează timpul minim rămas, în secunde."""

    x1 = graph.nodes[node]["x"]
    y1 = graph.nodes[node]["y"]

    x2 = graph.nodes[goal]["x"]
    y2 = graph.nodes[goal]["y"]

    distance = math.hypot(x2 - x1, y2 - y1)

    return distance * min_seconds_per_meter


def find_path(graph, start, goal):
    """
    Calculează ruta optimă folosind A*.

    Include:
    - timpul de deplasare;
    - penalizările intersecțiilor intermediare;
    - alegerea celei mai rapide muchii paralele.

    Returnează:
        (path, total_time) sau (None, math.inf).
    """

    if start not in graph or goal not in graph:
        raise ValueError("Start sau goal nu există în graf.")

    if start == goal:
        return [start], 0.0

    min_seconds_per_meter = min(
        data["emergency_time_s"] / data["length_m"]
        for _, _, data in graph.edges(data=True)
    )

    initial_state = (None, start)

    open_set = [
        (
            heuristic(graph, start, goal, min_seconds_per_meter),
            0.0,
            initial_state
        )
    ]

    g_score = {initial_state: 0.0}
    came_from = {}

    while open_set:

        _, current_cost, state = heapq.heappop(open_set)

        previous, current = state

        if current_cost > g_score.get(state, math.inf):
            continue

        if current == goal:

            path = [current]
            reconstructed_state = state

            while reconstructed_state in came_from:
                reconstructed_state = came_from[reconstructed_state]
                path.append(reconstructed_state[1])

            path.reverse()

            return path, current_cost

        for neighbor in graph.neighbors(current):

            parallel_edges = graph.get_edge_data(current, neighbor)

            edge_cost = min(
                edge["emergency_time_s"]
                for edge in parallel_edges.values()
            )

            # Penalizăm nodul curent doar dacă este intermediar.
            intersection_penalty = 0.0

            if previous is not None:
                intersection_penalty = get_node_penalty(
                    graph.nodes[current]
                )

            tentative_cost = (
                current_cost
                + edge_cost
                + intersection_penalty
            )

            next_state = (current, neighbor)

            if tentative_cost < g_score.get(next_state, math.inf):

                g_score[next_state] = tentative_cost
                came_from[next_state] = state

                estimated_cost = tentative_cost + heuristic(
                    graph,
                    neighbor,
                    goal,
                    min_seconds_per_meter
                )

                heapq.heappush(
                    open_set,
                    (estimated_cost, tentative_cost, next_state)
                )

    return None, math.inf
