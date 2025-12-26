"""Configuração de persistência (SQLite/async minimal).

Este arquivo contém helpers para conectar a um banco leve para desenvolvimento.
"""
import os

DB_PATH = os.getenv("MULTIBOT_DB_PATH", ":memory:")

def get_db_path() -> str:
    return DB_PATH
