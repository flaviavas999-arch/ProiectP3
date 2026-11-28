
import networkx as nx
import math


def gaseste_nodul_apropiat(
    graf: nx.MultiDiGraph,
    coordonate: tuple[float, float]
) -> tuple:

    """
    Identifică nodul cel mai apropiat de coordonatele primite.

    Primește:
        graf: graful rutier.
        coordonate: coordonatele X și Y.

    Returnează:
        tuple: coordonatele nodului identificat.
    """

    if graf.number_of_nodes() == 0:
        raise ValueError("Graful nu conține noduri.")

    if len(coordonate) != 2:
        raise ValueError("Coordonatele trebuie să conțină X și Y.")

    x, y = map(float, coordonate)

    if not math.isfinite(x) or not math.isfinite(y):
        raise ValueError("Coordonatele trebuie să fie finite.")

    nod_apropiat = min(
        graf.nodes,
        key=lambda nod: math.dist((x, y), nod)
    )

    return nod_apropiat


def calculeaza_euristica(
    nod_curent: tuple,
    nod_final: tuple,
    viteza_maxima_kmh: float
) -> float:

    """
    Estimează timpul minim rămas până la destinație.

    Primește:
        nod_curent: poziția nodului curent.
        nod_final: poziția destinației.
        viteza_maxima_kmh: viteza maximă utilizată în graf.

    Returnează:
        float: timpul estimat în secunde.
    """

    if viteza_maxima_kmh <= 0:
        raise ValueError("Viteza maximă trebuie să fie pozitivă.")

    distanta = math.dist(nod_curent, nod_final)

    viteza_ms = viteza_maxima_kmh / 3.6

    timp_estimat = distanta / viteza_ms

    return timp_estimat


def _cost_minim_muchie(date_muchii: dict):

    """
    Determină costul minim dintre muchiile paralele
    care conectează două noduri.

    Ignoră muchiile blocate.
    """

    costuri = [
        date["timp_s"]
        for date in date_muchii.values()
        if not date.get("blocat", False)
    ]

    if not costuri:
        return None

    return min(costuri)


def calculeaza_ruta(
    graf: nx.MultiDiGraph,
    coordonate_start: tuple[float, float],
    coordonate_destinatie: tuple[float, float]
) -> dict:

    """
    Calculează cea mai rapidă rută folosind algoritmul A*.

    Primește:
        graf: graful rutier cu timpii de deplasare calculați.
        coordonate_start: poziția echipajului.
        coordonate_destinatie: poziția incidentului.

    Returnează:
        dict:
            gasita: dacă a fost găsită o rută.
            noduri: succesiunea nodurilor.
            muchii: segmentele parcurse.
            distanta_m: distanța totală.
            timp_s: timpul total estimat.
            mesaj: informații suplimentare.
    """

    if not isinstance(graf, nx.MultiDiGraph):
        raise TypeError("Graful trebuie să fie MultiDiGraph.")

    if graf.number_of_nodes() == 0:
        raise ValueError("Graful este gol.")

    # Identificăm nodurile de plecare și destinație
    nod_plecare = gaseste_nodul_apropiat(
        graf,
        coordonate_start
    )

    nod_destinatie = gaseste_nodul_apropiat(
        graf,
        coordonate_destinatie
    )

    # Verificăm dacă există o rută validă
    viteze = []

    for _, _, _, date in graf.edges(keys=True, data=True):

        if date.get("blocat", False):
            continue

        if "timp_s" not in date:
            raise ValueError(
                "Costurile muchiilor nu au fost calculate."
            )

        if not math.isfinite(float(date["timp_s"])) or date["timp_s"] <= 0:
            raise ValueError("Există costuri de deplasare invalide.")

        viteza = float(date["viteza_kmh"])

        if not math.isfinite(viteza) or viteza <= 0:
            raise ValueError("Există viteze de deplasare invalide.")

        if "lungime_m" not in date or date["lungime_m"] <= 0:
            raise ValueError("Există lungimi de segmente invalide.")

        viteze.append(viteza)

    if not viteze:
        raise ValueError("Nu există muchii disponibile pentru rutare.")

    # Viteza maximă este utilizată pentru euristica A*
    viteza_maxima = max(viteze)

    # Definim funcția euristică
    def euristica(nod_curent, nod_final):

        return calculeaza_euristica(
            nod_curent,
            nod_final,
            viteza_maxima
        )

    # Definim costul muchiilor paralele
    def cost_muchie(nod_start, nod_final, date_muchii):

        return _cost_minim_muchie(date_muchii)

    # Executăm algoritmul A*
    try:

        drum = nx.astar_path(
            graf,
            nod_plecare,
            nod_destinatie,
            heuristic=euristica,
            weight=cost_muchie
        )

    except nx.NetworkXNoPath:

        return {
            "gasita": False,
            "noduri": [],
            "muchii": [],
            "distanta_m": 0.0,
            "timp_s": 0.0,
            "mesaj": "Nu există un traseu disponibil."
        }

    # Identificăm muchia optimă dintre fiecare pereche de noduri
    muchii_parcurse = []

    distanta_totala = 0.0
    timp_total = 0.0

    for i in range(len(drum) - 1):

        nod_start = drum[i]
        nod_final = drum[i + 1]

        date_muchii = graf[nod_start][nod_final]

        # Selectăm muchia cu timpul minim
        muchie_aleasa = min(
            (
                (cheie, date)
                for cheie, date in date_muchii.items()
                if not date.get("blocat", False)
            ),
            key=lambda element: element[1]["timp_s"]
        )

        cheie, date = muchie_aleasa

        distanta = float(date["lungime_m"])
        timp = float(date["timp_s"])

        distanta_totala += distanta
        timp_total += timp

        muchii_parcurse.append({
            "edge_id": date["edge_id"],
            "cheie": cheie,
            "nod_start": nod_start,
            "nod_final": nod_final,
            "lungime_m": distanta,
            "timp_s": timp
        })

    return {
        "gasita": True,
        "noduri": drum,
        "muchii": muchii_parcurse,
        "distanta_m": distanta_totala,
        "timp_s": timp_total,
        "mesaj": "Ruta calculată cu succes."
    }
