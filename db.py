import os
from pymongo import MongoClient
from dotenv import load_dotenv
from pathlib import Path

# Cargar .env desde la carpeta raíz del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

_client = None

def get_db():
    global _client

    uri = os.getenv("MONGODB_URI")
    db_name = os.getenv("MONGODB_DB")

    if not uri or not db_name:
        raise RuntimeError("Faltan variables de entorno MONGODB_URI o MONGODB_DB")

    if _client is None:
        _client = MongoClient(uri)

    return _client[db_name]
