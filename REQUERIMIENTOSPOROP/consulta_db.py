import logging
from pathlib import Path

import pandas as pd
import pyodbc

from config import settings


def construir_cadena_conexion():
    if not settings.sql_server or not settings.sql_database:
        raise RuntimeError(
            "Faltan variables de entorno: SQL_SERVER o SQL_DATABASE"
        )

    server = (
        f"tcp:{settings.sql_server},{settings.sql_port}"
        if settings.sql_port
        else settings.sql_server
    )

    if settings.sql_user and settings.sql_password:
        auth = f"UID={settings.sql_user};PWD={settings.sql_password};"
    else:
        auth = "Trusted_Connection=yes;"

    return (
        f"DRIVER={{{settings.odbc_driver}}};"
        f"SERVER={server};"
        f"DATABASE={settings.sql_database};"
        f"{auth}"
        f"Encrypt={settings.odbc_encrypt};"
        f"TrustServerCertificate={settings.odbc_trust_server_certificate};"
        "Connection Timeout=30;"
    )


def obtener_conexion():
    logging.info("Conectando a SQL Server de origen...")
    return pyodbc.connect(construir_cadena_conexion())


def leer_query(nombre_archivo="query.txt"):
    ruta_query = Path(__file__).resolve().parent / nombre_archivo
    if not ruta_query.exists():
        raise FileNotFoundError(f"No existe el archivo: {nombre_archivo}")

    with open(ruta_query, "r", encoding="utf-8") as archivo:
        return archivo.read()


def ejecutar_consulta():
    query = leer_query()
    with obtener_conexion() as conn:
        return pd.read_sql(query, conn)
