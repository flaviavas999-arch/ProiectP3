
from pathlib import Path
import json

from shapely.geometry import shape


# ==================================================
# PROJECT PATHS
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_DIR / "Date_Brute" / "Critical_Inf.geojson"
OUTPUT_DIR = PROJECT_DIR / "Database" / "Seeds"
OUTPUT_FILE = OUTPUT_DIR / "critical_infrastructure.geojson"


# ==================================================
# CONFIGURATION
# ==================================================

EXCLUDED_MALLS = {
    "Centrul Comercial Dallas",
    "Glass Gallery",
    "A Center"
}


# ==================================================
# CLASSIFICATION
# ==================================================

def classify_element(properties):

    amenity = properties.get("amenity")
    power = properties.get("power")
    man_made = properties.get("man_made")
    shop = properties.get("shop")

    # Education
    if amenity in {"school", "kindergarten", "university"}:
        return "EDUCATION", amenity.upper()

    # Healthcare
    if amenity in {"clinic", "doctors"}:
        return "HEALTHCARE", amenity.upper()

    # Energy
    if power in {"substation", "plant", "generator"}:
        return "ENERGY", power.upper()

    # Water infrastructure
    if man_made in {"water_works", "wastewater_plant"}:
        return "WATER", man_made.upper()

    # Public administration
    if amenity == "townhall":
        return "ADMINISTRATION", "TOWNHALL"

    # Communications
    if man_made == "mast":
        return "COMMUNICATIONS", "MAST"

    # Shopping malls
    if shop == "mall":
        name = properties.get("name")

        if not name or name.strip() in EXCLUDED_MALLS:
            return None

        return "COMMERCIAL", "MALL"

    return None


# ==================================================
# VALIDATION
# ==================================================

def validate_geojson(data):

    errors = []
    seen_ids = set()

    valid_geometries = 0
    invalid_geometries = 0
    empty_geometries = 0

    valid_categories = {
        "EDUCATION",
        "HEALTHCARE",
        "ENERGY",
        "WATER",
        "ADMINISTRATION",
        "COMMUNICATIONS",
        "COMMERCIAL"
    }

    valid_geometry_types = {
        "Point",
        "MultiPoint",
        "LineString",
        "MultiLineString",
        "Polygon",
        "MultiPolygon"
    }

    for index, feature in enumerate(data.get("features", []), start=1):

        properties = feature.get("properties", {})
        geometry = feature.get("geometry")

        osm_id = properties.get("osm_id")
        name = properties.get("name")
        category = properties.get("category")

        # Validate OSM ID
        if not osm_id:
            errors.append(f"Feature {index}: missing OSM ID")

        elif osm_id in seen_ids:
            errors.append(f"Feature {index}: duplicate OSM ID {osm_id}")

        else:
            seen_ids.add(osm_id)

        # Validate name
        if not name or not name.strip():
            errors.append(f"Feature {index}: missing name")

        # Validate category
        if category not in valid_categories:
            errors.append(f"Feature {index}: invalid category")

        # Validate subcategory
        if not properties.get("subcategory"):
            errors.append(f"Feature {index}: missing subcategory")

        # Validate geometry existence
        if not geometry:
            errors.append(f"Feature {index}: missing geometry")
            invalid_geometries += 1
            continue

        geometry_type = geometry.get("type")

        if geometry_type not in valid_geometry_types:
            errors.append(f"Feature {index}: invalid geometry type")
            invalid_geometries += 1
            continue

        if not geometry.get("coordinates"):
            errors.append(f"Feature {index}: missing coordinates")
            invalid_geometries += 1
            continue

        # Validate geometry using Shapely
        try:
            shapely_geometry = shape(geometry)

            if shapely_geometry.is_empty:
                errors.append(f"Feature {index}: empty geometry")
                empty_geometries += 1
                invalid_geometries += 1

            elif not shapely_geometry.is_valid:
                errors.append(f"Feature {index}: invalid geometry")
                invalid_geometries += 1

            else:
                valid_geometries += 1

        except Exception as error:
            errors.append(f"Feature {index}: geometry error - {error}")
            invalid_geometries += 1

    print("\n========== GEOMETRY REPORT ==========")
    print(f"Valid geometries: {valid_geometries}")
    print(f"Invalid geometries: {invalid_geometries}")
    print(f"Empty geometries: {empty_geometries}")
    print("=====================================")

    return errors


# ==================================================
# DATA ANALYSIS
# ==================================================

def analyze_data():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    selected_features = []
    counts = {}

    unnamed_count = 0
    excluded_malls = []

    for feature in data.get("features", []):

        properties = feature.get("properties", {})
        classification = classify_element(properties)

        if classification is None:

            if properties.get("shop") == "mall":
                excluded_malls.append(
                    properties.get("name") or "Unnamed"
                )

            continue

        category, subcategory = classification
        osm_id = properties.get("@id")

        if not osm_id:
            print("Warning: object without OSM ID skipped.")
            continue

        # Preserve original name when available
        original_name = properties.get("name")

        if original_name and original_name.strip():
            name = original_name.strip()
        else:
            name = f"Unnamed ({osm_id})"
            unnamed_count += 1

        # Build processed feature
        processed_feature = {
            "type": "Feature",
            "geometry": feature.get("geometry"),
            "properties": {
                "osm_id": osm_id,
                "name": name,
                "category": category,
                "subcategory": subcategory,
                "operator": properties.get("operator"),
                "address": properties.get("addr:street"),
                "house_number": properties.get("addr:housenumber"),
                "city": properties.get("addr:city"),
                "postcode": properties.get("addr:postcode")
            }
        }

        selected_features.append(processed_feature)
        counts[category] = counts.get(category, 0) + 1

    # ==================================================
    # GEOMETRY TYPE REPORT
    # ==================================================

    geometry_counts = {}

    for feature in selected_features:

        geometry_type = feature["geometry"]["type"]

        geometry_counts[geometry_type] = (
            geometry_counts.get(geometry_type, 0) + 1
        )

    print("\n========== GEOMETRY TYPES ==========")

    for geometry_type, count in sorted(geometry_counts.items()):
        print(f"{geometry_type}: {count}")

    print("====================================")

    # ==================================================
    # BUILD OUTPUT GEOJSON
    # ==================================================

    output_data = {
        "type": "FeatureCollection",
        "name": "critical_infrastructure",
        "features": selected_features
    }

    # Validate
    errors = validate_geojson(output_data)

    if errors:

        print("\n========== VALIDATION FAILED ==========")

        for error in errors:
            print("-", error)

        return

    # Save output
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            output_data,
            file,
            ensure_ascii=False,
            indent=2
        )

    # ==================================================
    # FINAL REPORT
    # ==================================================

    print("\n========== ANALYSIS REPORT ==========")

    print(f"Raw objects: {len(data.get('features', []))}")
    print(f"Selected objects: {len(selected_features)}")
    print(f"Objects without original name: {unnamed_count}")

    print("\nCategory distribution:")

    for category, count in sorted(counts.items()):
        print(f"{category}: {count}")

    print("\nExcluded malls:")

    if excluded_malls:
        for name in excluded_malls:
            print(f"- {name}")
    else:
        print("None")

    print("\nValidation successful!")
    print(f"\nSaved to: {OUTPUT_FILE}")
    print("=====================================")


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":
    analyze_data()
