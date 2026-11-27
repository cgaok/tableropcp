import time
from datetime import date, datetime, time as hora, timedelta

from cargador_pedidos import cargar_pedidos
from db_destino import (
    crear_tablas_si_no_existen,
    existe_carga_para_fecha,
)


HORA_CARGA = hora(6, 0)
INTERVALO_REINTENTO_SEGUNDOS = 5 * 60


def actualizar_si_no_cargado_hoy():
    hoy = date.today()
    if existe_carga_para_fecha(hoy):
        print(f"Ya existe una carga de pedidos para {hoy}.")
        return

    cargar_pedidos()


def segundos_hasta_proxima_carga():
    ahora = datetime.now()
    proxima_carga = datetime.combine(ahora.date(), HORA_CARGA)
    if proxima_carga <= ahora:
        proxima_carga += timedelta(days=1)
    return max(1, (proxima_carga - ahora).total_seconds())


def main():
    print(
        "Iniciando actualización diaria de pedidos abiertos "
        "a las 06:00..."
    )
    tablas_creadas = False

    while True:
        try:
            if not tablas_creadas:
                crear_tablas_si_no_existen()
                tablas_creadas = True
            actualizar_si_no_cargado_hoy()
        except Exception as error:
            print(f"Error durante la carga de pedidos: {error}")
            print(
                f"Se reintentará en "
                f"{INTERVALO_REINTENTO_SEGUNDOS // 60} minutos."
            )
            time.sleep(INTERVALO_REINTENTO_SEGUNDOS)
            continue

        espera = segundos_hasta_proxima_carga()
        print(
            f"Próxima verificación en {espera / 3600:.2f} horas."
        )
        time.sleep(espera)


if __name__ == "__main__":
    main()
