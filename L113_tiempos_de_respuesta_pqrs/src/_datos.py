"""Funciones compartidas para leer las solicitudes PQRS de los dos canales."""

import pandas as pd

# Nombre del canal -> archivo con sus solicitudes
ARCHIVOS_POR_CANAL = {
    "letter": "data/historical_requests_letter.csv.gz",
    "web": "data/historical_requests_web.csv.gz",
}


def leer_solicitudes():
    """Lee las solicitudes de ambos canales y las une en un solo DataFrame.

    - Elimina las filas idénticas dentro de cada canal (solicitudes repetidas).
      Las filas sin `record_id` se conservan: son solicitudes válidas.
    - Agrega la columna `channel` con el nombre del canal.
    - Convierte `in_date` y `out_date` en fechas; `out_date` queda vacía
      (NaT) en las solicitudes pendientes.
    """
    partes = []
    for canal, ruta in ARCHIVOS_POR_CANAL.items():
        solicitudes_del_canal = pd.read_csv(ruta)
        solicitudes_del_canal = solicitudes_del_canal.drop_duplicates()
        solicitudes_del_canal["channel"] = canal
        partes.append(solicitudes_del_canal)

    solicitudes = pd.concat(partes, ignore_index=True)

    solicitudes["in_date"] = pd.to_datetime(solicitudes["in_date"])
    solicitudes["out_date"] = pd.to_datetime(solicitudes["out_date"])
    return solicitudes
