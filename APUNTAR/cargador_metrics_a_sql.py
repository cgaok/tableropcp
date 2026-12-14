from datetime import datetime, timedelta

import pandas as pd

from consulta_db_metrics import ejecutar_consulta
from db_destino import obtener_conexion_destino


def _normalizar_valor(valor):
    if pd.isna(valor):
        return None
    if hasattr(valor, "to_pydatetime"):
        return valor.to_pydatetime()
    if hasattr(valor, "item"):
        return valor.item()
    return valor


def cargar_desde_metrics(fecha):
    fecha_str = fecha.strftime("%Y-%m-%d")
    fecha_hasta = fecha + timedelta(days=1)
    fecha_hasta_str = fecha_hasta.strftime("%Y-%m-%d")

    df = ejecutar_consulta(fecha_str, fecha_hasta_str)

    if df is None or df.empty:
        print("No se obtuvieron registros de Metrics.")
        return

    columnas = [
        "FechaProduccion", "HoraInicio", "HoraFin", "CantidadHoras",
        "CodigoApontamiento", "DescripcionApontamiento", "Turno",
        "Operador", "NumeroOrden", "CantidadPlanificada",
        "DescripcionOrdenProduccion",
        "CantidadProducida", "DesperdicioAcerto", "DesperdicioVirando",
        "Actividad", "Elemento", "Proceso", "CodigoRecurso",
        "PesoMedioGramos", "Observaciones", "ProduccionMedia",
    ]

    faltantes = [columna for columna in columnas if columna not in df.columns]
    if faltantes:
        raise RuntimeError(
            f"La query de APUNTAR no devuelve columnas requeridas: {faltantes}"
        )

    datos = []
    for _, row in df.iterrows():
        datos.append(
            tuple(
                _normalizar_valor(row[columna])
                for columna in columnas
            )
        )

    sql = """
        INSERT INTO dbo.Apuntar
        (
            [FechaProduccion], [HoraInicio], [HoraFin], [CantidadHoras],
            [CodigoApontamiento], [DescripcionApontamiento], [Turno],
            [Operador], [NumeroOrden], [CantidadPlanificada],
            [DescripcionOrdenProduccion],
            [CantidadProducida], [DesperdicioAcerto], [DesperdicioVirando],
            [Actividad], [Elemento], [Proceso], [CodigoRecurso],
            [PesoMedioGramos], [Observaciones], [ProduccionMedia]
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    with obtener_conexion_destino() as conn:
        cursor = conn.cursor()
        cursor.fast_executemany = True
        cursor.executemany(sql, datos)
        conn.commit()

    print(f"Insertados {len(datos)} registros en dbo.Apuntar para {fecha_str}.")
