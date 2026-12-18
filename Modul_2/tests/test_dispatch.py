
from Modul_2.Graph.graph_manager import GraphManager
from Modul_2.Dispatch.dispatch_engine import DispatchEngine
from Modul_2.Dispatch.dispatch_engine import Incident

# Inițializăm Dispatch Engine.
graph_manager = GraphManager()

# Încărcăm rețeaua rutieră din PostgreSQL.
graph_manager.load_nodes()
graph_manager.load_edges()

dispatch_engine = DispatchEngine(graph_manager)

print("\n--- TEST DISPATCH STATIONS ---")

# Testăm stațiile SAJ.
saj_stations = dispatch_engine.get_available_stations("SAJ")

print(f"\nStații SAJ disponibile: {len(saj_stations)}")

for station in saj_stations:
    print(
        f"{station['name']} | "
        f"Echipaje: {station['available_crews']} | "
        f"Nod rutier: {station['node_id']}"
    )

# Testăm stațiile ISU.
isu_stations = dispatch_engine.get_available_stations("ISU")

print(f"\nStații ISU disponibile: {len(isu_stations)}")

for station in isu_stations:
    print(
        f"{station['name']} | "
        f"Echipaje: {station['available_crews']} | "
        f"Nod rutier: {station['node_id']}"
    )

# Verificăm dacă toate stațiile au date valide.
for station in saj_stations + isu_stations:
    assert station["station_id"] is not None
    assert station["available_crews"] > 0
    assert station["node_id"] is not None

print("\nTEST PASSED: Stațiile și nodurile rutiere au fost identificate.")
# Testăm și spitalele.
hospital_stations = dispatch_engine.get_available_stations("HOSPITAL")

print(f"\nSpitale disponibile: {len(hospital_stations)}")

for station in hospital_stations:
    print(
        f"{station['name']} | "
        f"Echipaje: {station['available_crews']} | "
        f"Nod rutier: {station['node_id']}"
    )
for station in saj_stations + isu_stations + hospital_stations:
    assert station["station_id"] is not None
    assert station["available_crews"] > 0
    assert station["node_id"] is not None

# Testăm clasamentul stațiilor după timpul de intervenție.
print("\n--- TEST STATION RANKING ---")

# Alegem un nod rutier din Timișoara pentru incident.
incident_node = 16576142

for category in ("SAJ", "ISU", "HOSPITAL"):
    ranked_stations = dispatch_engine.rank_stations_by_travel_time(
        incident_node,
        category
    )
    assert len(ranked_stations) > 0, (
    f"Nu s-au găsit rute pentru categoria {category}."
    )

    print(f"\nClasament {category}:")

    for index, station in enumerate(ranked_stations, start=1):
        print(
            f"{index}. {station['name']} | "
            f"Timp: {station['travel_time_s']:.2f} secunde | "
            f"Echipaje: {station['available_crews']}"
        )

    # Verificăm ordinea crescătoare a timpilor.
    for i in range(len(ranked_stations) - 1):
        assert (
            ranked_stations[i]["travel_time_s"]
            <= ranked_stations[i + 1]["travel_time_s"]
        )

print("\nTEST PASSED: Stațiile sunt sortate corect după timpul de intervenție.")

# TEST DISPATCH PLANNING
print("\n--- TEST DISPATCH PLANNING ---")

incident = Incident(
    incident_id=1,
    node_id=16576142,
    severity="CRITICAL",
    required_crews={
        "SAJ": 3,
        "ISU": 2,
        "HOSPITAL": 1
    }
)

result = dispatch_engine.plan_dispatch(incident)

print(f"\nIncident ID: {result.incident_id}")
print(f"Necesar acoperit complet: {result.fully_covered}")

print("\nEchipaje alocate:")

for assignment in result.assignments:
    print(
        f"{assignment.category} | "
        f"{assignment.station_name} | "
        f"Stație ID: {assignment.station_id} | "
        f"Timp: {assignment.travel_time_s:.2f} secunde"
    )

print("\nDeficite:")

for category, shortage in result.shortages.items():
    print(f"{category}: {shortage}")

# Verificăm numărul total alocat pe categorii.
for category, required in incident.required_crews.items():
    assigned = sum(
        1
        for assignment in result.assignments
        if assignment.category == category
    )

    assert assigned + result.shortages[category] == required

assert len(result.assignments) == 6
assert result.fully_covered is True

print("\nTEST PASSED: Planificarea alocării funcționează corect.")
