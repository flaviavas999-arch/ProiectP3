
import psycopg
from psycopg import sql


DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "crissis_route_manager",
    "user": "postgres",
    "password": "1170"
}


def get_connection():
    """
    Connect to the project database.
    """
    return psycopg.connect(**DB_CONFIG)


def get_admin_connection():
    """
    Connect to PostgreSQL's administrative database.
    Used to manage project database creation.
    """
    admin_config = DB_CONFIG.copy()
    admin_config["dbname"] = "postgres"

    return psycopg.connect(**admin_config)


def create_database_if_missing():
    """
    Create the project database only if it does not exist.
    Existing databases are never dropped or recreated.
    """

    database_name = DB_CONFIG["dbname"]

    with get_admin_connection() as connection:

        # CREATE DATABASE cannot run inside a transaction.
        connection.autocommit = True

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT 1
                FROM pg_database
                WHERE datname = %s;
                """,
                (database_name,)
            )

            exists = cursor.fetchone() is not None

            if exists:
                print(
                    f"Database '{database_name}' already exists."
                )
                return False

            cursor.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier(database_name)
                )
            )

            print(
                f"Database '{database_name}' created successfully."
            )

            return True
