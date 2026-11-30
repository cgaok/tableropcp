from datetime import datetime, time, timedelta

import pyodbc

from config import settings


TABLA_DESTINO = "dbo.SaldoActualPorLocalDeStock"


def obtener_conexion_destino():
    if not settings.sql_server_local or not settings.sql_database_local:
        raise RuntimeError(
            "Faltan variables de entorno: SQL_SERVER_LOCAL o "
            "SQL_DATABASE_LOCAL"
        )

    server = (
        f"tcp:{settings.sql_server_local},{settings.sql_port_local}"
        if settings.sql_port_local
        else settings.sql_server_local
    )

    conn_str = (
        f"DRIVER={{{settings.odbc_driver}}};"
        f"SERVER={server};"
        f"DATABASE={settings.sql_database_local};"
        f"UID={settings.sql_user_local};"
        f"PWD={settings.sql_password_local};"
        f"Encrypt={settings.odbc_encrypt};"
        f"TrustServerCertificate={settings.odbc_trust_server_certificate};"
        "Connection Timeout=30;"
    )

    print(
        f"Conectando destino: {server} / {settings.sql_database_local}"
    )
    connection = pyodbc.connect(conn_str, timeout=10)
    print("Conexión destino correcta")
    return connection


def existe_carga_para_fecha(fecha):
    fecha_hasta = fecha + timedelta(days=1)
    inicio = datetime.combine(fecha, time.min)
    fin = datetime.combine(fecha_hasta, time.min)

    query = f"""
        SELECT CASE
            WHEN EXISTS
            (
                SELECT 1
                FROM {TABLA_DESTINO}
                WHERE FechaCarga >= ?
                  AND FechaCarga < ?
            )
            THEN 1
            ELSE 0
        END
    """

    with obtener_conexion_destino() as conn:
        cursor = conn.cursor()
        cursor.execute(query, inicio, fin)
        return bool(cursor.fetchone()[0])


def eliminar_cargas_mayores_a_30_dias():
    query = f"""
        DELETE FROM {TABLA_DESTINO}
        WHERE FechaCarga < DATEADD(DAY, -15, SYSDATETIME())
    """

    with obtener_conexion_destino() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        eliminados = cursor.rowcount
        conn.commit()

    print(
        f"Eliminados {eliminados} registros con más de 30 días "
        "de antigüedad."
    )
