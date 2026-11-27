import time
from datetime import date, timedelta

from cargador_metrics_a_sql import cargar_desde_metrics
from db_destino import eliminar_apuntar_fechas


INTERVALO_SEGUNDOS = 5 * 60
DIAS_A_CARGAR = 4


def actualizar_ultimos_dias():
    hoy = date.today()
    fecha_desde = hoy - timedelta(days=DIAS_A_CARGAR - 1)
    fecha_hasta = hoy + timedelta(days=1)

    print(
        f"\nActualizando Apuntar desde {fecha_desde} "
        f"hasta {hoy}"
    )
    eliminar_apuntar_fechas(fecha_desde, fecha_hasta)

    for desplazamiento in range(DIAS_A_CARGAR - 1, -1, -1):
        cargar_desde_metrics(hoy - timedelta(days=desplazamiento))


print("Iniciando proceso de actualización de Apuntar cada 5 minutos...")

while True:
    try:
        actualizar_ultimos_dias()
    except Exception as error:
        print(f"Error durante la ejecución: {error}")

    print("Esperando 5 minutos...")
    time.sleep(INTERVALO_SEGUNDOS)