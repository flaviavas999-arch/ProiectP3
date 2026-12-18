
from pathlib import Path
import sys
import subprocess

import psycopg
from psycopg import sql


# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent

SCHEMA_DIR = PROJECT_DIR / "Database" / "Schema"
SCRIPTS_DIR = PROJECT_DIR / "Colectare_Date"

DATABASE_NAME = "crissis_route_manager"


# Import the existing database configuration.
sys.path.insert(0, str(PROJECT_DIR))

from Database.Conn.conn_db import DB_CONFIG


# ============================================================
# LOGGING
# ============================================================

def print_stage(message):
    print("\n" + "=" * 65)
    print(message)
    print("=" * 65)


# ============================================================
# DATABASE CREATION
# ============================================================

def create_database_if_missing():

    print_stage("DATABASE CHECK")

    admin_config = DB_CONFIG.copy()
    admin_config["dbname"] = "postgres"

    with psycopg.connect(**admin_config) as connection:

        connection.autocommit = True

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT 1
                FROM pg_database
                WHERE datname = %s;
                """,
                (DATABASE_NAME,)
            )

            exists = cursor.fetchone() is not None

            if exists:
                print(f"Database '{DATABASE_NAME}' already exists.")
                print("Existing database will NOT be deleted.")
                return

            cursor.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier(DATABASE_NAME)
                )
            )

            print(f"Database '{DATABASE_NAME}' created.")


# ============================================================
# SQL SCHEMA EXECUTION
# ============================================================

def execute_sql_file(filename):

    file_path = SCHEMA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"SQL schema file not found: {file_path}"
        )

    query = file_path.read_text(encoding="utf-8").strip()

    if not query:
        print(f"Skipping empty SQL file: {filename}")
        return

    print(f"Executing: {filename}")

    with psycopg.connect(**DB_CONFIG) as connection:

        with connection.cursor() as cursor:
            cursor.execute(query, prepare=False)

    print(f"Completed: {filename}")


def create_schema():

    print_stage("DATABASE SCHEMA")

    schema_files = [
        "01_Extensions.sql",
        "02_Tables.sql",
        "03_Indexes.sql",
        "04_Constarints.sql",
    ]

    for filename in schema_files:
        execute_sql_file(filename)


# ============================================================
# PYTHON SCRIPT EXECUTION
# ============================================================

def run_script(filename):

    script_path = SCRIPTS_DIR / filename

    if not script_path.exists():
        raise FileNotFoundError(
            f"Python script not found: {script_path}"
        )

    print_stage(f"RUNNING {filename}")

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_DIR,
        check=True
    )


# ============================================================
# STATIC DATA PREPROCESSING
# ============================================================

def preprocess_data():

    print_stage("STATIC DATA PREPROCESSING")

    scripts = [
        "analyze_osm.py",
        "analyze_crit_inf.py",
        "preprocess_nodes.py",
        "preprocess_roads.py",
    ]

    for filename in scripts:
        run_script(filename)


# ============================================================
# DATA IMPORT
# ============================================================

def import_data():

    print_stage("DATA IMPORT")

    scripts = [
        "import_boundaries.py",
        "Import_Data.py",
        "import_crit_inf.py",
        "import_roads.py",
    ]

    for filename in scripts:
        run_script(filename)


# ============================================================
# INITIAL SIMULATION DATA
# ============================================================

def seed_initial_data():

    print_stage("INITIAL CREW INVENTORY")

    execute_sql_file("05_Manual_Data.sql")


# ============================================================
# DATABASE VALIDATION
# ============================================================

def validate_database():

    print_stage("DATABASE VALIDATION")

    with psycopg.connect(**DB_CONFIG) as connection:

        with connection.cursor() as cursor:

            tables = [
                "administrative_units",
                "study_area",
                "emergency_stations",
                "critical_infrastructure",
                "road_nodes",
                "roads",
            ]

            counts = {}

            for table in tables:

                cursor.execute(
                    sql.SQL("SELECT COUNT(*) FROM {}").format(
                        sql.Identifier(table)
                    )
                )

                counts[table] = cursor.fetchone()[0]

            print("\nDATABASE RECORD COUNTS")

            for table, count in counts.items():
                print(f"{table:<30} {count:>10,}")

            if any(count == 0 for count in counts.values()):
                raise RuntimeError(
                    "Validation failed: at least one required table is empty."
                )

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM emergency_stations
                WHERE available_crews > total_crews
                   OR available_crews < 0
                   OR total_crews < 0;
                """
            )

            invalid_inventory = cursor.fetchone()[0]

            if invalid_inventory:
                raise RuntimeError(
                    f"Invalid crew inventory records: {invalid_inventory}"
                )

    print("\nDatabase validation successful.")


# ============================================================
# BUILD PROCESS
# ============================================================

def main():

    print("\nCRISSIS ROUTE MANAGER")
    print("DATABASE BUILD")
    print("Starting initialization...")

    try:

        preprocess_data()

        create_database_if_missing()

        create_schema()

        import_data()

        seed_initial_data()

        validate_database()

        print_stage("BUILD COMPLETED SUCCESSFULLY")

    except Exception as error:

        print_stage("BUILD FAILED")
        print(f"Error: {error}")

        raise


if __name__ == "__main__":
    main()
