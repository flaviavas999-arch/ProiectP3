
from pathlib import Path

import numpy as np
import rasterio
import geopandas as gpd

from shapely.geometry import box


# ============================================================
# 1. CONFIGURAREA CĂILOR
# ============================================================

# Directorul principal Modul_3
PROJECT_DIR = Path(__file__).resolve().parents[1]

# Fișierele de intrare
DEM_PATH = PROJECT_DIR / "data" / "raster" / "DEM_Timisoara_Periurban_Clean.tif"

VECTOR_PATH = PROJECT_DIR / "data" / "vector" / "zona_periurbana_TM.shp"


# ============================================================
# 2. VERIFICAREA EXISTENȚEI FIȘIERELOR
# ============================================================

print("\n" + "=" * 60)
print("VERIFICAREA DATELOR DE INTRARE")
print("=" * 60)

if not DEM_PATH.exists():
    raise FileNotFoundError(f"DEM-ul nu a fost găsit: {DEM_PATH}")

if not VECTOR_PATH.exists():
    raise FileNotFoundError(f"Shapefile-ul nu a fost găsit: {VECTOR_PATH}")

print("\n[OK] DEM-ul a fost găsit.")
print("[OK] Shapefile-ul a fost găsit.")


# ============================================================
# 3. VERIFICAREA RASTERULUI DEM
# ============================================================

print("\n" + "=" * 60)
print("ANALIZA RASTERULUI DEM")
print("=" * 60)

with rasterio.open(DEM_PATH) as dem:

    print(f"\nFișier: {DEM_PATH.name}")
    print(f"CRS: {dem.crs}")
    print(f"Dimensiuni: {dem.width} x {dem.height} pixeli")
    print(f"Număr benzi: {dem.count}")
    print(f"Rezoluție: {dem.res} metri")
    print(f"NoData: {dem.nodata}")
    print(f"Dimensiune raster: {dem.width * dem.height:,} pixeli")

    # Calcularea statisticilor fără încărcarea
    # întregului raster în memoria RAM

    valoare_minima = np.inf
    valoare_maxima = -np.inf

    nr_pixeli_valizi = 0
    nr_pixeli_zero = 0

    for _, window in dem.block_windows(1):

        date = dem.read(1, window=window, masked=True)

        valori = date.compressed()

        if valori.size > 0:

            valoare_minima = min(valoare_minima, valori.min())
            valoare_maxima = max(valoare_maxima, valori.max())

            nr_pixeli_valizi += valori.size

            nr_pixeli_zero += np.count_nonzero(valori == 0)

    nr_pixeli_total = dem.width * dem.height
    nr_pixeli_nodata = nr_pixeli_total - nr_pixeli_valizi

    print("\n--- STATISTICI DEM ---")

    if nr_pixeli_valizi > 0:
        print(f"Altitudine minimă: {valoare_minima:.2f} m")
        print(f"Altitudine maximă: {valoare_maxima:.2f} m")
    else:
        print("ATENȚIE: Rasterul nu conține pixeli valizi.")

    print(f"Pixeli valizi: {nr_pixeli_valizi:,}")
    print(f"Pixeli NoData: {nr_pixeli_nodata:,}")
    print(f"Pixeli cu valoarea 0: {nr_pixeli_zero:,}")

    limite_raster = box(*dem.bounds)

    crs_raster = dem.crs


# ============================================================
# 4. VERIFICAREA DATELOR VECTORIALE
# ============================================================

print("\n" + "=" * 60)
print("ANALIZA DATELOR VECTORIALE")
print("=" * 60)

gdf = gpd.read_file(VECTOR_PATH)

print(f"\nFișier: {VECTOR_PATH.name}")
print(f"Număr de entități: {len(gdf)}")
print(f"CRS vector: {gdf.crs}")
print(f"Tipuri geometrice: {gdf.geom_type.value_counts().to_dict()}")

if gdf.empty:
    raise ValueError("Shapefile-ul nu conține geometrii.")

if gdf.crs is None:
    raise ValueError("Shapefile-ul nu are un sistem de coordonate definit.")

# Verificarea geometriilor

nr_geometrii_nule = gdf.geometry.isna().sum()
nr_geometrii_goale = gdf.geometry.is_empty.sum()
nr_geometrii_invalide = (~gdf.geometry.is_valid).sum()

print("\n--- VALIDITATE GEOMETRII ---")
print(f"Geometrii nule: {nr_geometrii_nule}")
print(f"Geometrii goale: {nr_geometrii_goale}")
print(f"Geometrii invalide: {nr_geometrii_invalide}")

# Verificarea suprapunerii spațiale

gdf_proiectat = gdf.to_crs(crs_raster)

limite_vector = gdf_proiectat.total_bounds

geometrie_vector = box(*limite_vector)

suprapunere = limite_raster.intersects(geometrie_vector)

print("\n--- SUPRAPUNERE SPAȚIALĂ ---")
print(f"CRS raster și vector identic: {gdf.crs == crs_raster}")
print(f"Suprapunere raster-vector: {suprapunere}")


# ============================================================
# 5. CONCLUZII
# ============================================================

print("\n" + "=" * 60)
print("FINALIZAREA VERIFICĂRILOR")
print("=" * 60)

if suprapunere and nr_geometrii_invalide == 0:
    print("[OK] Datele sunt pregătite pentru etapele următoare.")
else:
    print("[ATENȚIE] Există probleme care trebuie investigate.")

if nr_pixeli_zero > 0:
    print("[ATENȚIE] Rasterul conține în continuare valori 0.")

print("\nVerificarea datelor s-a încheiat.")
