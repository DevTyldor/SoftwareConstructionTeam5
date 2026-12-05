import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

DATABASE_URL = os.environ.get("DATABASE_URL")

# DIT ZOU NOOIT MOETEN GEBEUREN, AUB MELDEN AAN TEAM ALS DIT GEBEURT
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set, copy .env.example to .env and fill it in")


def get_connection():
    with psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=5) as connection:
        yield connection
