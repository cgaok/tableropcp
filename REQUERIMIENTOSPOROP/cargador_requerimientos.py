import pandas as pd

from consulta_db import ejecutar_consulta
from db_destino import obtener_conexion_destino


COLUMNAS = [
    ("Maquina", "Maquina"),
    ("IdActividad", "IdActividad"),
    ("FechaInicio", "FechaInicio"),
    ("FechaEntregaOp", "FechaEntregaOp"),
    ("CodActividad", "CodActividad"),
    ("Op", "Op"),
    ("Material", "Material"),
    ("CodItem", "CodItem"),
    ("UnidadSolicitada", "UnidadSolicitada"),
    ("CantidadSolicitada", "CantidadSolicitada"),
    ("CantidadAtendida", "CantidadAtendida"),
    ("CantidadTotal", "CantidadTotal"),
]


def _normalizar_valor(valor):
    if pd.isna(valor):
        return None
    if hasattr(valor, "to_pydatetime"):
        return valor.to_pydatetime()
    if hasattr(valor, "item"):
        return valor.item()
    return valor


def cargar_requerimientos():
    df = ejecutar_consulta()
    if df is None:
        raise RuntimeError(
            "La consulta de requerimientos no devolvió un resultado."
        )

    columnas_faltantes = [
        origen for origen, _ in COLUMNAS if origen not in df.columns
    ]
    if columnas_faltantes:
        raise RuntimeError(
            "La query de requerimientos no devuelve columnas requeridas: "
            f"{columnas_faltantes}"
        )

    datos = [
        tuple(_normalizar_valor(row[origen]) for origen, _ in COLUMNAS)
        for _, row in df.iterrows()
    ]

    sql_insert = """
        INSERT INTO dbo.RequerimientosMaterialesPorOP
        (
            [Maquina], [IdActividad], [FechaInicio], [FechaEntregaOp],
            [CodActividad], [Op], [Material], [CodItem],
            [UnidadSolicitada], [CantidadSolicitada], [CantidadAtendida],
            [CantidadTotal]
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    conn = obtener_conexion_destino()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dbo.RequerimientosMaterialesPorOP")

        if datos:
            cursor.fast_executemany = True
            cursor.executemany(sql_insert, datos)

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    print(
        f"Cargados {len(datos)} requerimientos "
        "en dbo.RequerimientosMaterialesPorOP."
    )
