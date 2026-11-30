import time
from datetime import datetime, time as hora, timedelta

from cargador_saldo import cargar_saldo
from db_destino import (
    eliminar_cargas_mayores_a_30_dias,
    existe_carga_para_fecha,
)


HORA_CARGA = hora(6, 0)
INTERVALO_REINTENTO_SEGUNDOS = 5 * 60


def actualizar_si_no_cargado_hoy():
    ahora = datetime.now()
    if ahora.time() < HORA_CARGA:
        print(
            "Todavía no son las 06:00; se esperará al horario de carga."
        )
        return

    eliminar_cargas_mayores_a_30_dias()

    hoy = ahora.date()
    if existe_carga_para_fecha(hoy):
        print(f"Ya existe una carga de saldo para {hoy}.")
        return

    cargar_saldo()


def segundos_hasta_proxima_carga():
    ahora = datetime.now()
    proxima_carga = datetime.combine(ahora.date(), HORA_CARGA)
    if proxima_carga <= ahora:
        proxima_carga += timedelta(days=1)
    return max(1, (proxima_carga - ahora).total_seconds())


def main():
    print(
        "Iniciando actualización diaria del saldo por local "
        "de stock a las 06:00..."
    )

    while True:
        try:
            actualizar_si_no_cargado_hoy()
        except Exception as error:
            print(f"Error durante la carga del saldo: {error}")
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
