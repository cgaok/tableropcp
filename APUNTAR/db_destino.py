import pyodbc
from pathlib import Path

from config import settings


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


def obtener_ultimo_id_apontamento():

    query = """
        SELECT ISNULL(MAX(IdApontamento), 0)
        FROM InfoDeProd
    """

    with obtener_conexion_destino() as conn:

        cursor = conn.cursor()

        cursor.execute(query)

        return cursor.fetchone()[0]


def leer_query(nombre_archivo):

    rutas = [
        Path(nombre_archivo),
        Path(__file__).resolve().parent / nombre_archivo,
        Path.cwd() / nombre_archivo,
    ]

    for ruta in rutas:
        if ruta.exists():
            with open(
                ruta,
                "r",
                encoding="utf-8"
            ) as archivo:
                return archivo.read()

    raise FileNotFoundError(
        f"No existe el archivo: {nombre_archivo}"
    )


def crear_tabla_base_datos_extendidos_planner():

    query = """
        IF OBJECT_ID(N'dbo.ExtendidosPlanner', N'U') IS NULL
        BEGIN
            CREATE TABLE dbo.ExtendidosPlanner (
                Recurso NVARCHAR(255) NULL,
                Fecha DATE NULL,
                Indicador NVARCHAR(255) NULL,
                Valor FLOAT NULL,
                Hora_Consulta DATETIME NULL,
                FechaCarga DATETIME DEFAULT GETDATE()
            )
        END
        ELSE
        BEGIN
            IF COL_LENGTH('dbo.ExtendidosPlanner', 'Hora_Consulta') IS NULL
            BEGIN
                ALTER TABLE dbo.ExtendidosPlanner
                ADD Hora_Consulta DATETIME NULL
            END
        END
    """

    with obtener_conexion_destino() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()


def eliminar_kpis_fecha(fecha):

    query = leer_query(
        "actualizar_kpis_diarios.txt"
    )

    with obtener_conexion_destino() as conn:

        cursor = conn.cursor()

        cursor.execute(
            query,
            fecha
        )

        filas = cursor.rowcount

        conn.commit()

    print(
        f"KPIs eliminados para {fecha}: {filas}"
    )


def eliminar_apuntar_fechas(fecha_desde, fecha_hasta):
    query = """
        DELETE FROM dbo.Apuntar
        WHERE FechaProduccion >= ?
          AND FechaProduccion < ?
    """

    with obtener_conexion_destino() as conn:
        cursor = conn.cursor()
        cursor.execute(query, fecha_desde, fecha_hasta)
        filas = cursor.rowcount
        conn.commit()

    print(
        f"Registros de Apuntar eliminados entre "
        f"{fecha_desde} y {fecha_hasta}: {filas}"
    )