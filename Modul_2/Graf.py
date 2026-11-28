
import geopandas as gpd
import networkx as nx
import pandas as pd

from shapely.geometry import LineString
import math


# Sistemul de coordonate utilizat în proiect
CRS_PROIECT = "EPSG:32634"


def valideaza_retea(retea: gpd.GeoDataFrame) -> bool:
    """
    Verifică dacă rețeaua rutieră respectă structura necesară.

    Primește:
        retea: GeoDataFrame cu segmentele rutiere.

    Returnează:
        True dacă datele sunt valide.
        Ridică ValueError dacă există probleme.
    """

    if not isinstance(retea, gpd.GeoDataFrame):
        raise TypeError("Datele trebuie să fie un GeoDataFrame.")

    if retea.empty:
        raise ValueError("Rețeaua rutieră este goală.")

    coloane_obligatorii = {
        "edge_id",
        "geometry",
        "oneway",
        "speed_kmh"
    }

    coloane_lipsa = coloane_obligatorii - set(retea.columns)

    if coloane_lipsa:
        raise ValueError(
            f"Lipsesc coloanele obligatorii: {coloane_lipsa}"
        )

    if retea.crs is None:
        raise ValueError("Rețeaua rutieră nu are CRS definit.")

    if retea.crs.to_epsg() != 32634:
        raise ValueError(
            f"CRS incorect. Așteptat: {CRS_PROIECT}, "
            f"primit: {retea.crs}"
        )

    if retea["edge_id"].isnull().any():
        raise ValueError("Există segmente fără ID.")

    if retea["edge_id"].duplicated().any():
        raise ValueError("ID-urile segmentelor trebuie să fie unice.")

    for index, rand in retea.iterrows():

        geometrie = rand.geometry

        if geometrie is None or geometrie.is_empty:
            raise ValueError(
                f"Geometrie lipsă la indexul {index}."
            )

        if not isinstance(geometrie, LineString):
            raise ValueError(
                f"Segmentul {index} nu este LineString."
            )

        if not geometrie.is_valid:
            raise ValueError(
                f"Geometrie invalidă la indexul {index}."
            )

        viteza = rand["speed_kmh"]

        if pd.isna(viteza) or not math.isfinite(float(viteza)):
            raise ValueError(
                f"Viteză invalidă la segmentul {rand['edge_id']}."
            )

        if float(viteza) <= 0:
            raise ValueError(
                f"Viteza trebuie să fie pozitivă: {rand['edge_id']}."
            )

    return True


def identifica_noduri(
    geometrie: LineString,
    precizie: int = 3
) -> tuple:

    """
    Identifică nodurile de început și sfârșit ale unui segment.

    Primește:
        geometrie: geometria unui segment rutier.
        precizie: numărul de zecimale păstrate pentru coordonate.

    Returnează:
        (nod_start, nod_final)
    """

    coordonate = list(geometrie.coords)

    if len(coordonate) < 2:
        raise ValueError("Segmentul trebuie să aibă minimum două coordonate.")

    nod_start = (
        round(coordonate[0][0], precizie),
        round(coordonate[0][1], precizie)
    )

    nod_final = (
        round(coordonate[-1][0], precizie),
        round(coordonate[-1][1], precizie)
    )

    return nod_start, nod_final


def _interpreteaza_sens(valoare) -> str:

    """
    Interpretează atributul oneway.

    Returnează:
        'dus'     - circulație într-un singur sens.
        'invers'  - circulație în sens invers geometriei.
        'ambele'  - circulație în ambele sensuri.
    """

    if pd.isna(valoare):
        raise ValueError("Valoarea oneway nu poate fi lipsă.")

    if isinstance(valoare, bool):
        return "dus" if valoare else "ambele"

    valoare = str(valoare).strip().lower()

    if valoare in ("yes", "true", "1", "da"):
        return "dus"

    if valoare in ("-1", "reverse"):
        return "invers"

    if valoare in ("no", "false", "0", "nu"):
        return "ambele"

    raise ValueError(f"Valoare oneway necunoscută: {valoare}")


def construieste_graf(
    retea: gpd.GeoDataFrame,
    precizie: int = 3
) -> nx.MultiDiGraph:

    """
    Construiește graful rutier utilizând NetworkX.

    Primește:
        retea: GeoDataFrame cu rețeaua stradală.
        precizie: precizia coordonatelor nodurilor.

    Returnează:
        nx.MultiDiGraph: graful rutier construit.
    """

    valideaza_retea(retea)

    graf = nx.MultiDiGraph()

    graf.graph["crs"] = CRS_PROIECT

    for _, rand in retea.iterrows():

        geometrie = rand.geometry

        edge_id = str(rand["edge_id"])

        viteza = float(rand["speed_kmh"])

        lungime = float(geometrie.length)

        sens = _interpreteaza_sens(rand["oneway"])

        # Identificarea nodurilor
        nod_start, nod_final = identifica_noduri(
            geometrie,
            precizie
        )

        if nod_start == nod_final:
            raise ValueError(
                f"Segmentul {edge_id} are nodurile identice."
            )

        # Adăugarea nodurilor în graf
        graf.add_node(
            nod_start,
            x=nod_start[0],
            y=nod_start[1]
        )

        graf.add_node(
            nod_final,
            x=nod_final[0],
            y=nod_final[1]
        )

        # Atributele comune ale segmentului
        atribute = {
            "edge_id": edge_id,
            "lungime_m": lungime,
            "viteza_kmh": viteza,
            "road_type": rand.get("road_type", "necunoscut")
        }

        # Circulație în sensul geometriei
        if sens == "dus":

            graf.add_edge(
                nod_start,
                nod_final,
                key=f"{edge_id}_dus",
                **atribute,
                sens="dus"
            )

        # Circulație în sens invers geometriei
        elif sens == "invers":

            graf.add_edge(
                nod_final,
                nod_start,
                key=f"{edge_id}_invers",
                **atribute,
                sens="invers"
            )

        # Circulație în ambele sensuri
        elif sens == "ambele":

            graf.add_edge(
                nod_start,
                nod_final,
                key=f"{edge_id}_dus",
                **atribute,
                sens="dus"
            )

            graf.add_edge(
                nod_final,
                nod_start,
                key=f"{edge_id}_invers",
                **atribute,
                sens="invers"
            )

    valideaza_graf(graf)

    return graf


def valideaza_graf(graf: nx.MultiDiGraph) -> bool:

    """
    Verifică structura grafului construit.

    Primește:
        graf: MultiDiGraph.

    Returnează:
        True dacă graful este valid.
    """

    if not isinstance(graf, nx.MultiDiGraph):
        raise TypeError("Graful trebuie să fie MultiDiGraph.")

    if graf.number_of_nodes() == 0:
        raise ValueError("Graful nu conține noduri.")

    if graf.number_of_edges() == 0:
        raise ValueError("Graful nu conține muchii.")

    for nod_start, nod_final, cheie, date in graf.edges(
        keys=True,
        data=True
    ):

        if "edge_id" not in date:
            raise ValueError("Există muchii fără edge_id.")

        if "lungime_m" not in date:
            raise ValueError("Există muchii fără lungime.")

        if date["lungime_m"] <= 0:
            raise ValueError("Există muchii cu lungime invalidă.")

    return True

