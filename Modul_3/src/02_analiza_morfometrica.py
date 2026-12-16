
from pathlib import Path

import numpy as np
import rasterio


# ============================================================
# 1. CONFIGURAREA CĂILOR
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

DEM_PATH = (
    PROJECT_DIR / "data" / "raster" /
    "DEM_Timisoara_Periurban_Clean.tif"
)

OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SLOPE_PATH = OUTPUT_DIR / "slope.tif"
ASPECT_PATH = OUTPUT_DIR / "aspect.tif"


# ============================================================
# 2. CITIREA DEM-ULUI
# ============================================================

print("\n" + "=" * 60)
print("ANALIZA MORFOMETRICĂ A TERENULUI")
print("=" * 60)

with rasterio.open(DEM_PATH) as src:

    dem = src.read(1, masked=True).astype("float64")

    profile = src.profile.copy()

    transform = src.transform

    crs = src.crs

    print("\nDEM încărcat cu succes!")
    print(f"CRS: {crs}")
    print(f"Dimensiuni: {src.width} x {src.height}")
    print(f"Rezoluție: {src.res}")

# Extragem valorile și masca NoData
dem_values = dem.filled(np.nan)

valid_mask = ~np.isnan(dem_values)


# ============================================================
# 3. CALCULUL PANTEI (SLOPE)
# ============================================================

print("\nCalculăm panta terenului...")

# Rezoluția pixelilor
with rasterio.open(DEM_PATH) as src:
    pixel_x = abs(src.transform.a)
    pixel_y = abs(src.transform.e)

# Derivatele parțiale
gradient_y, gradient_x = np.gradient(
    dem_values, pixel_y, pixel_x
)

# Panta în grade
slope = np.degrees(
    np.arctan(
        np.sqrt(gradient_x ** 2 + gradient_y ** 2)
    )
)

# Eliminăm valorile din zonele NoData
slope[~valid_mask] = np.nan

print("Panta a fost calculată.")


# ============================================================
# 4. CALCULUL ORIENTĂRII VERSANȚILOR (ASPECT)
# ============================================================

print("\nCalculăm orientarea versanților...")

# Calculul orientării în grade
aspect = np.degrees(
    np.arctan2(-gradient_x, gradient_y)
)

# Convertim în intervalul 0-360
aspect = (aspect + 360) % 360

# Zonele plane nu au orientare definită
aspect[slope == 0] = -1

# Eliminăm valorile NoData
aspect[~valid_mask] = np.nan

print("Orientarea versanților a fost calculată.")


# ============================================================
# 5. SALVAREA RASTERELOR
# ============================================================

print("\nSalvăm rezultatele...")

profile.update(
    dtype="float32",
    count=1,
    nodata=-9999,
    compress="lzw"
)

# Salvare Slope
with rasterio.open(SLOPE_PATH, "w", **profile) as dst:

    dst.write(
        np.where(np.isfinite(slope), slope, -9999)
        .astype("float32"),
        1
    )

# Salvare Aspect
with rasterio.open(ASPECT_PATH, "w", **profile) as dst:

    dst.write(
        np.where(np.isfinite(aspect), aspect, -9999)
        .astype("float32"),
        1
    )


# ============================================================
# 6. STATISTICI
# ============================================================

print("\n" + "=" * 60)
print("STATISTICI MORFOMETRICE")
print("=" * 60)

print(f"\nPanta minimă: {np.nanmin(slope):.2f} grade")
print(f"Panta maximă: {np.nanmax(slope):.2f} grade")
print(f"Panta medie: {np.nanmean(slope):.2f} grade")

aspect_valid = aspect[(aspect >= 0) & (aspect <= 360)]

if aspect_valid.size > 0:
    print(f"\nAspect minim: {aspect_valid.min():.2f} grade")
    print(f"Aspect maxim: {aspect_valid.max():.2f} grade")

print("\n" + "=" * 60)
print("PROCESARE FINALIZATĂ")
print("=" * 60)

print(f"\nRaster Slope: {SLOPE_PATH}")
print(f"Raster Aspect: {ASPECT_PATH}")
