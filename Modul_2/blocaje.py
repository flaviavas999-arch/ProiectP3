
import networkx as nx


def _valideaza_graf(graf: nx.MultiDiGraph) -> None:
    """Verifică dacă obiectul primit este un MultiDiGraph."""

    if not isinstance(graf, nx.MultiDiGraph):
        raise TypeError("Graful trebuie să fie MultiDiGraph.")


def _normalizeaza_id_uri(id_uri_drumuri) -> set[str]:
    """Transformă ID-urile primite într-o mulțime de stringuri."""

    if isinstance(id_uri_drumuri, str):
        id_uri_drumuri = [id_uri_drumuri]

    try:
        id_uri = list(id_uri_drumuri)
    except TypeError:
        raise TypeError("ID-urile trebuie transmise într-o listă.")

    if any(id is None for id in id_uri):
        raise ValueError("ID-urile nu pot conține valori None.")

    return {str(id) for id in id_uri}


def _verifica_id_uri_existente(
    graf: nx.MultiDiGraph,
    id_uri: set[str]
) -> None:
    """Verifică dacă toate ID-urile există în graf."""

    id_uri_existente = {
        str(date["edge_id"])
        for _, _, _, date in graf.edges(keys=True, data=True)
        if "edge_id" in date
    }

    id_uri_invalide = id_uri - id_uri_existente

    if id_uri_invalide:
        raise ValueError(
            f"Următoarele ID-uri nu există în graf: {id_uri_invalide}"
        )


def blocheaza_drum(
    graf: nx.MultiDiGraph,
    id_uri_drumuri: list[str]
) -> nx.MultiDiGraph:

    """
    Marchează unul sau mai multe drumuri ca blocate.

    Primește:
        graf: graful rutier.
        id_uri_drumuri: ID-urile segmentelor blocate.

    Returnează:
        MultiDiGraph: copie a grafului cu drumurile blocate.

    Toate muchiile cu același edge_id sunt blocate,
    inclusiv ambele sensuri ale unui drum bidirecțional.
    """

    _valideaza_graf(graf)

    id_uri = _normalizeaza_id_uri(id_uri_drumuri)

    if not id_uri:
        raise ValueError("Trebuie specificat cel puțin un drum.")

    _verifica_id_uri_existente(graf, id_uri)

    graf_actualizat = graf.copy()

    for _, _, _, date in graf_actualizat.edges(
        keys=True,
        data=True
    ):

        if str(date["edge_id"]) in id_uri:
            date["blocat"] = True

    return graf_actualizat


def deblocheaza_drum(
    graf: nx.MultiDiGraph,
    id_uri_drumuri: list[str]
) -> nx.MultiDiGraph:

    """
    Reactivează unul sau mai multe drumuri.

    Primește:
        graf: graful rutier actual.
        id_uri_drumuri: ID-urile segmentelor de reactivat.

    Returnează:
        MultiDiGraph: copie a grafului cu drumurile deblocate.
    """

    _valideaza_graf(graf)

    id_uri = _normalizeaza_id_uri(id_uri_drumuri)

    if not id_uri:
        raise ValueError("Trebuie specificat cel puțin un drum.")

    _verifica_id_uri_existente(graf, id_uri)

    graf_actualizat = graf.copy()

    for _, _, _, date in graf_actualizat.edges(
        keys=True,
        data=True
    ):

        if str(date["edge_id"]) in id_uri:
            date["blocat"] = False

    return graf_actualizat


def actualizeaza_graf_activ(
    graf_baza: nx.MultiDiGraph,
    id_uri_blocate: list[str] | None = None
) -> nx.MultiDiGraph:

    """
    Generează graful activ pornind de la graful de bază
    și lista actuală de drumuri blocate.

    Primește:
        graf_baza: graful rutier original.
        id_uri_blocate: lista ID-urilor blocate.

    Returnează:
        MultiDiGraph: graful activ actualizat.
    """

    _valideaza_graf(graf_baza)

    if id_uri_blocate is None:
        id_uri_blocate = []

    id_uri = _normalizeaza_id_uri(id_uri_blocate)

    _verifica_id_uri_existente(graf_baza, id_uri)

    graf_activ = graf_baza.copy()

    for _, _, _, date in graf_activ.edges(
        keys=True,
        data=True
    ):

        date["blocat"] = str(date["edge_id"]) in id_uri

    return graf_activ


def obtine_drumuri_blocate(
    graf: nx.MultiDiGraph
) -> list[str]:

    """
    Returnează lista ID-urilor segmentelor blocate.

    Primește:
        graf: graful rutier.

    Returnează:
        list[str]: ID-urile drumurilor blocate.
    """

    _valideaza_graf(graf)

    drumuri = {
        str(date["edge_id"])
        for _, _, _, date in graf.edges(keys=True, data=True)
        if date.get("blocat", False)
    }

    return sorted(drumuri)
