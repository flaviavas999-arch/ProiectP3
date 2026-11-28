
import networkx as nx
import math


def calculeaza_timp_deplasare(
    lungime_m: float,
    viteza_kmh: float
) -> float:

    """
    Calculează timpul necesar parcurgerii unui segment rutier.

    Primește:
        lungime_m: lungimea segmentului în metri.
        viteza_kmh: viteza de deplasare în km/h.

    Returnează:
        float: timpul de deplasare în secunde.
    """

    if not math.isfinite(lungime_m) or lungime_m <= 0:
        raise ValueError("Lungimea trebuie să fie pozitivă.")

    if not math.isfinite(viteza_kmh) or viteza_kmh <= 0:
        raise ValueError("Viteza trebuie să fie pozitivă.")

    viteza_ms = viteza_kmh / 3.6

    timp_secunde = lungime_m / viteza_ms

    return timp_secunde


def actualizeaza_costuri(
    graf: nx.MultiDiGraph,
    factori_viteza: dict[str, float] | None = None
) -> nx.MultiDiGraph:

    """
    Calculează și actualizează timpii de deplasare
    pentru toate muchiile grafului.

    Primește:
        graf: graful rutier NetworkX.
        factori_viteza: dicționar opțional care asociază
                        fiecărui edge_id un factor de viteză.
                        Exemplu: {"DRUM_1": 0.7}

    Returnează:
        nx.MultiDiGraph: o copie a grafului cu timpi actualizați.
    """

    if not isinstance(graf, nx.MultiDiGraph):
        raise TypeError("Graful trebuie să fie MultiDiGraph.")

    if graf.number_of_edges() == 0:
        raise ValueError("Graful nu conține muchii.")

    if factori_viteza is None:
        factori_viteza = {}

    if not isinstance(factori_viteza, dict):
        raise TypeError("Factorii de viteză trebuie să fie un dicționar.")

    # Verificarea factorilor de viteză
    for edge_id, factor in factori_viteza.items():

        if not isinstance(edge_id, str):
            raise TypeError("ID-urile segmentelor trebuie să fie string.")

        if isinstance(factor, bool) or not isinstance(factor, (int, float)):
            raise TypeError(
                f"Factor de viteză invalid pentru {edge_id}."
            )

        if not math.isfinite(factor) or not 0 < factor <= 1:
            raise ValueError(
                f"Factorul pentru {edge_id} trebuie să fie "
                "mai mare decât 0 și cel mult 1."
            )

    # Lucrăm pe o copie pentru a păstra graful original
    graf_actualizat = graf.copy()

    for nod_start, nod_final, cheie, date in graf_actualizat.edges(
        keys=True,
        data=True
    ):

        if "edge_id" not in date:
            raise ValueError("Muchie fără edge_id.")

        if "lungime_m" not in date:
            raise ValueError("Muchie fără lungime_m.")

        if "viteza_kmh" not in date:
            raise ValueError("Muchie fără viteza_kmh.")

        # Păstrăm viteza inițială pentru recalculări ulterioare
        if "viteza_initiala_kmh" not in date:
            date["viteza_initiala_kmh"] = date["viteza_kmh"]

        viteza_initiala = float(date["viteza_initiala_kmh"])

        edge_id = date["edge_id"]

        # Factorul implicit este 1 (fără reducerea vitezei)
        factor = factori_viteza.get(edge_id, 1.0)

        # Calculăm viteza efectivă
        viteza_actuala = viteza_initiala * factor

        # Calculăm timpul de parcurgere
        timp = calculeaza_timp_deplasare(
            lungime_m=float(date["lungime_m"]),
            viteza_kmh=viteza_actuala
        )

        # Salvăm valorile în atributele muchiei
        date["viteza_kmh"] = viteza_actuala
        date["timp_s"] = timp

    return graf_actualizat
