
import psycopg


DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "crissis_route_manager",
    "user": "postgres",
    "password": "1170"
}


def get_connection():
    """
    Establish and return a PostgreSQL connection.
    """
    return psycopg.connect(**DB_CONFIG)
