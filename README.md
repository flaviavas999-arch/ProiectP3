# CrisisRoute Manager — Modulul 4

Prototip desktop pentru proiectul de Programare 3. Interfața este construită cu **PyQt6**, harta cu **Folium + GeoPandas**, incidentele sunt persistate în **SQLite**, iar condițiile meteo sunt preluate prin **Open-Meteo**.

> **Important:** locațiile resurselor, zonele de risc, blocajele, drumurile, incidentele și traseul din acest pachet sunt date **sintetice / demonstrative**. Nu reprezintă infrastructură verificată și aplicația nu trebuie folosită pentru coordonarea unor intervenții reale.

## 1. Pornire în Windows

Deschide un terminal în folderul `CrisisRoute_Modul4` și rulează:

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python run_app.py
```

La prima pornire aplicația creează automat baza SQLite `data/crisisroute.db` și încarcă două incidente fictive din `data/demo_incidents.json`.

Pentru a vedea numai harta demonstrativă, fără să instalezi PyQt6, poți deschide `data/harta_demo_timisoara.html` într-un browser. Pentru regenerarea ei:

```powershell
python build_demo_map.py
```

Harta de bază folosește dale cartografice online, deci este necesară conexiune la internet.

## 2. Ce conține interfața

- **Înregistrare incident:** adresă/reper, căutare de adresă, coordonate sau click pe hartă, tip, severitate, resurse (Ambulanță / Pompieri / Ambele), număr de echipaje și observații.
- **Hartă:** drumuri schematice, resurse demo, zone de risc, blocaje, incidente și o rută demonstrativă; straturile pot fi activate/dezactivate din controlul hărții.
- **Meteo:** temperatură, umiditate, precipitații, vânt și rafale din Open-Meteo.
- **Persistență:** SQLite păstrează incidentele; interogările SQL folosesc parametri `?`.
- **Integrare Modulul 2:** incidentul este trimis într-un fișier JSON Lines, iar aplicația poate încărca un GeoJSON cu ruta calculată.

Căutarea unei adrese este la cerere și folosește Nominatim / OpenStreetMap. Operatorul trebuie să verifice punctul rezultat pe hartă. Pentru utilizarea unui serviciu public de geocodare, respectați politica de utilizare și atribuirea OpenStreetMap.

## 3. Date demonstrative

| Fișier | Conținut |
|---|---|
| `data/demo_resources.geojson` | spitale, stații ISU și ambulanțe fictive |
| `data/demo_risk_zones.geojson` | poligoane demonstrative de risc |
| `data/demo_roadblocks.geojson` | blocaje punctuale fictive |
| `data/demo_roads.geojson` | coridoare rutiere schematice, nu rețeaua reală |
| `data/demo_incidents.json` | două incidente fictive |
| `data/demo_route.geojson` | traseu demonstrativ fictiv |
| `data/harta_demo_timisoara.html` | hartă interactivă standalone pentru previzualizare |

Fișierele GeoJSON sunt distribuite în coordonate geografice WGS84 (longitudine, latitudine). Harta este centrată aproximativ pe Timișoara.

## 4. Contract de integrare cu Modulul 2

Pentru prima versiune am ales o integrare simplă prin fișiere, astfel încât modulele să poată fi dezvoltate separat și să nu depindă de importuri circulare.

### Modulul 4 → Modulul 2: incident nou

La salvarea unui incident, aplicația adaugă o linie JSON în:

`integration/incidents_to_module2.jsonl`

Exemplu de mesaj:

```json
{
  "event": "new_incident",
  "sent_at": "2026-12-12T12:30:00+02:00",
  "incident": {
    "id": "CR-1234ABCD",
    "location_name": "Punct selectat pe hartă",
    "latitude": 45.7489,
    "longitude": 21.2087,
    "incident_type": "Inundație",
    "severity": "Ridicată",
    "resources": ["Ambulanță", "Pompieri"],
    "teams_needed": 2,
    "status": "În așteptare",
    "notes": "Exemplu"
  }
}
```

Modulul 2 poate citi ultima linie sau poate urmări fișierul. Când integrarea finală va fi decisă în echipă, metoda `Module2Adapter.send_incident()` din `crisisroute/integration.py` poate fi înlocuită cu apelul funcției/clasei colegului.

### Modulul 2 → Modulul 4: rută calculată

Modulul 2 trebuie să scrie ruta în:

`integration/route_from_module2.geojson`

Format acceptat: `FeatureCollection` cu cel puțin un `Feature` de tip `LineString` (sau un singur `Feature` cu geometrie `LineString`). Coordonatele trebuie să fie **WGS84 / EPSG:4326**, ordonate `[longitudine, latitudine]`, ca în GeoJSON standard. Exemplul minim:

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {"name": "Ruta calculată de Modulul 2"},
      "geometry": {
        "type": "LineString",
        "coordinates": [[21.2140, 45.7500], [21.2200, 45.7540], [21.2360, 45.7475]]
      }
    }
  ]
}
```

În Modulul 4 apasă **„Reîncarcă ruta din Modulul 2”** pentru a citi și afișa traseul nou. Dacă fișierul încă nu există, aplicația afișează ruta fictivă din `data/demo_route.geojson`.

Dacă Modulul 2 lucrează în Stereo 70 (`EPSG:3844`), colegul trebuie să reproiecteze ruta în EPSG:4326 înainte de export, de exemplu folosind GeoPandas:

```python
ruta_gdf = ruta_gdf.set_crs("EPSG:3844", allow_override=True).to_crs("EPSG:4326")
ruta_gdf.to_file("integration/route_from_module2.geojson", driver="GeoJSON")
```

Folosiți `set_crs` numai dacă știți sigur că coordonatele sursă sunt în EPSG:3844; dacă `GeoDataFrame` are deja CRS corect definit, apelați direct `to_crs`.

## 5. API meteo

`crisisroute/weather_service.py` apelează endpoint-ul public `https://api.open-meteo.com/v1/forecast` cu coordonatele Timișoarei. În prototip se citesc condițiile curente: temperatură, umiditate, precipitații, cod meteo, viteza vântului și rafale.

Valorile sunt informații meteo orientative. Textul din interfață nu este o avertizare oficială și nu înlocuiește comunicările autorităților sau serviciilor meteorologice.

## 6. Legătura cu laboratoarele

- **Laboratorul 2 / Spatial ETL:** GeoJSON, citirea și transformarea datelor prin GeoPandas.
- **Laboratoarele 4–6:** rețele și grafuri sunt consumate de interfață ca rezultat; algoritmii Dijkstra / A* rămân în Modulul 2.
- **Laboratoarele 7–8:** severitatea și zonele tematice pot primi ulterior clase/scoruri calculate de colegul responsabil.
- **Laboratorul 9:** SQLite, `CREATE TABLE`, `INSERT`, `SELECT` și interogări parametrizate.
- **Laboratorul 10:** pregătirea pentru PostGIS; în prototip se folosește SQLite local ca să poată lucra echipa înainte să existe baza comună.

În fișierele încărcate, PyQt apare ca direcție pentru aplicația desktop viitoare, dar nu există un exemplu complet de interfață PyQt. Codul UI din acest pachet este, prin urmare, implementarea inițială pentru proiect, nu reproducerea unui laborator de GUI.

## 7. Structura proiectului

```text
CrisisRoute_Modul4/
├── run_app.py
├── build_demo_map.py
├── requirements.txt
├── README.md
├── crisisroute/
│   ├── main_window.py
│   ├── map_view.py
│   ├── storage.py
│   ├── integration.py
│   ├── weather_service.py
│   ├── geocoding.py
│   └── paths.py
├── data/
│   ├── demo_*.geojson / demo_incidents.json
│   └── harta_demo_timisoara.html
└── integration/
    └── (fișierele de schimb dintre Modulele 2 și 4)
```

## 8. Ce trebuie decis împreună cu echipa

1. Dacă schimbul cu Modulul 2 rămâne prin fișiere sau va deveni apel direct de funcții.
2. Numele exacte ale câmpurilor din payload-ul de incident și ale fișierului de rută.
3. CRS-ul folosit intern de colegul de rutare și momentul conversiei în WGS84.
4. Dacă proiectul final folosește SQLite sau PostGIS ca bază de date comună.
5. De unde provin avertizările meteo oficiale; Open-Meteo din acest prototip furnizează condiții/forecast, nu un flux de alerte oficiale locale.

## 9. Teste rapide

Din folderul proiectului, după instalarea dependențelor, rulează:

```powershell
python -m unittest discover -s tests -v
```

Testele verifică salvarea și citirea incidentelor din SQLite, încărcarea datelor demonstrative și schimbul de fișiere dintre Modulul 4 și Modulul 2. Pentru interfața grafică este necesară instalarea PyQt6 și PyQt6-WebEngine din `requirements.txt`.


### Remediere pentru PyQt6 WebEngine

Dacă versiunea inițială afișa `TypeError` la `QWebEngineView.load()`, proiectul reparat convertește calea locală în `QUrl` folosind `QUrl.fromLocalFile(...)`. De asemenea, harta folosește stratul OpenStreetMap pentru a evita solicitarea unei chei API Carto pentru fundal.

## Selectarea coordonatelor prin click pe hartă

În aplicația desktop, fă click pe zona dorită a hărții. Coordonatele se completează în câmpurile **Latitudine** și **Longitudine** din formularul incidentului. Conexiunea JavaScript–Python folosește Qt WebChannel și se inițializează după încărcarea completă a hărții Leaflet.
