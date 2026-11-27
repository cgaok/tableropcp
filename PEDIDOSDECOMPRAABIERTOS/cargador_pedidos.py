from datetime import datetime

import pandas as pd

from consulta_db import ejecutar_consulta
from db_destino import obtener_conexion_destino


COLUMNAS = [
    ("NroPedido", "NumeroPedido"),
    ("Status_OC", "Status"),
    ("DtPedido", "FechaPedido"),
    ("CodCliente", "CodigoCliente"),
    ("RazaoSocial", "RazonSocial"),
    ("CodItem", "CodigoItem"),
    ("Title", "Descripcion"),
    ("Quantidade", "Cantidad"),
    ("Qtde_Atendida", "CantidadAtendida"),
    ("Unidade", "Unidad"),
    ("DtEntrega", "FechaEntrega"),
    ("Encerrado", "Cerrado"),
    ("Moneda", "Moneda"),
    ("Precio_Unitario", "PrecioUnitario"),
]


def _normalizar_valor(valor):
    if pd.isna(valor):
        return None
    if hasattr(valor, "to_pydatetime"):
        return valor.to_pydatetime()
    if hasattr(valor, "item"):
        return valor.item()
    return valor


def _convertir_cerrado(valor):
    valor = _normalizar_valor(valor)
    if valor is None:
        return None
    if isinstance(valor, bool):
        return valor

    valor_normalizado = str(valor).strip().lower()
    if valor_normalizado == "n":
        return False
    if valor_normalizado == "s":
        return True

    raise ValueError(
        f"Valor inesperado para Encerrado: {valor!r}. "
        "Se esperaba 'N' o 'S'."
    )


def cargar_pedidos():
    df = ejecutar_consulta()
    if df is None:
        raise RuntimeError("La consulta de pedidos no devolvió un resultado.")

    columnas_faltantes = [
        origen for origen, _ in COLUMNAS if origen not in df.columns
    ]
    if columnas_faltantes:
        raise RuntimeError(
            "La query de pedidos no devuelve columnas requeridas: "
            f"{columnas_faltantes}"
        )

    fecha_carga = datetime.now().replace(microsecond=0)
    datos = []
    for _, row in df.iterrows():
        registro = []
        for origen, destino in COLUMNAS:
            valor = row[origen]
            if destino == "Cerrado":
                valor = _convertir_cerrado(valor)
            else:
                valor = _normalizar_valor(valor)
            registro.append(valor)
        registro.append(fecha_carga)
        datos.append(tuple(registro))

    sql_insert = """
        INSERT INTO dbo.PedidosDeCompraAbiertos
        (
            [NumeroPedido], [Status], [FechaPedido], [CodigoCliente],
            [RazonSocial], [CodigoItem], [Descripcion], [Cantidad],
            [CantidadAtendida], [Unidad], [FechaEntrega], [Cerrado],
            [Moneda], [PrecioUnitario], [FechaCarga]
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    conn = obtener_conexion_destino()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dbo.PedidosDeCompraAbiertos")

        if datos:
            cursor.fast_executemany = True
            cursor.executemany(sql_insert, datos)

        cursor.execute(
            """
                INSERT INTO dbo.PedidosDeCompraAbiertosCarga
                    (FechaProceso, FechaCarga, CantidadRegistros)
                VALUES (?, ?, ?)
            """,
            fecha_carga.date(),
            fecha_carga,
            len(datos),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    print(
        f"Cargados {len(datos)} pedidos abiertos "
        f"en dbo.PedidosDeCompraAbiertos."
    )
