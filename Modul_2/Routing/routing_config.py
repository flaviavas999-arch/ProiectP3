
# Penalizări de timp pentru traversarea nodurilor (secunde).

INTERSECTION_PENALTIES = {
    "TRAFFIC_SIGNALS": 8.0,
    "STOP": 5.0,
    "GIVE_WAY": 3.0,
    "CROSSING": 2.0,
}

# Penalizări pentru intersecții fără un tip OSM specific.
STREET_COUNT_PENALTIES = {
    3: 2.0,
    4: 4.0,
    5: 4.0,
}

# Penalizare implicită pentru nodurile simple.
DEFAULT_NODE_PENALTY = 0.0

def get_node_penalty(node_data):
    """
    Returnează penalizarea de timp pentru traversarea unui nod.
    """

    node_type = node_data.get("node_type")
    street_count = node_data.get("street_count", 0)

    # Prioritate pentru tipurile explicite OSM.
    if node_type in INTERSECTION_PENALTIES:
        return INTERSECTION_PENALTIES[node_type]

    # Pentru nodurile fără tip, folosim numărul de străzi.
    return STREET_COUNT_PENALTIES.get(
        street_count,
        DEFAULT_NODE_PENALTY
    )
