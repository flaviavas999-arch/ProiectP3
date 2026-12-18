
from pathlib import Path
import json

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_DIR / "Date_Brute" / "Statii_SAJ_ISU.geojson"
OUTPUT_DIR = PROJECT_DIR / "Database" / "Seeds"
OUTPUT_FILE = OUTPUT_DIR / "emergency_services.geojson"


def classify_element(properties):

    if (
        properties.get("emergency") == "ambulance_station"
        or properties.get("amenity") == "ambulance_station"
    ):
        return "SAJ"

    if properties.get("amenity") == "fire_station":
        return "ISU"

    if (
        properties.get("amenity") == "hospital"
        and properties.get("emergency") == "yes"
    ):
        return "HOSPITAL"

    return None


def validate_geojson(data):

    errors = []
    features = data.get("features", [])
    seen_ids = set()

    for index, feature in enumerate(features, start=1):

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
        if category not in {"SAJ", "ISU", "HOSPITAL"}:
            errors.append(f"Feature {index}: invalid category")

        # Validate geometry
        if not geometry or geometry.get("type") != "Point":
            errors.append(f"Feature {index}: invalid geometry type")
            continue

        coordinates = geometry.get("coordinates", [])

        if len(coordinates) != 2:
            errors.append(f"Feature {index}: invalid coordinates")
            continue

        lon, lat = coordinates

        if not (-180 <= lon <= 180):
            errors.append(f"Feature {index}: invalid longitude")

        if not (-90 <= lat <= 90):
            errors.append(f"Feature {index}: invalid latitude")

    return errors

def generate_data_report(data):

    fields = [
        "name",
        "address",
        "house_number",
        "city",
        "postcode",
        "operator"
    ]

    print("\n========== DATA COMPLETENESS REPORT ==========")

    for field in fields:

        missing = [
            feature["properties"].get("osm_id")
            for feature in data["features"]
            if not feature["properties"].get(field)
        ]

        print(f"\n{field}:")
        print(f"  Missing: {len(missing)}/{len(data['features'])}")

        if missing:
            for osm_id in missing:
                print(f"    - {osm_id}")

    print("\n===============================================")

def analyze_osm_data():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    selected_features = []

    counts = {
        "SAJ": 0,
        "ISU": 0,
        "HOSPITAL": 0
    }

    for feature in data["features"]:

        properties = feature.get("properties", {})
        category = classify_element(properties)

        if category is None:
            continue

        # Preserve original properties and add our category
        
        processed_feature = {
            "type": "Feature",
            "geometry": feature["geometry"],
            "properties": {
                "osm_id": properties.get("@id"),
                "name": properties.get("name", "Unnamed"),
                "category": category,
                "address": properties.get("addr:street"),
                "house_number": properties.get("addr:housenumber"),
                "city": properties.get("addr:city"),
                "postcode": properties.get("addr:postcode"),
                "operator": properties.get("operator")
            }
        }


        selected_features.append(processed_feature)
        counts[category] += 1

    output_data = {
        "type": "FeatureCollection",
        "name": "emergency_services",
        "features": selected_features
    }
    errors = validate_geojson(output_data)

    if errors:
        print("\nValidation failed:")
        for error in errors:
            print(f"- {error}")
        return

    print("\nValidation successful!")
    generate_data_report(output_data)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            output_data,
            file,
            ensure_ascii=False,
            indent=2
        )

    print(f"Raw objects: {len(data['features'])}")
    print(f"Selected objects: {len(selected_features)}")

    for category, count in counts.items():
        print(f"{category}: {count}")

    print(f"\nSaved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    analyze_osm_data()
