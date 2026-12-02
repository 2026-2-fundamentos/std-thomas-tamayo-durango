from pathlib import Path

import numpy as np
import pandas as pd

from ._datos import leer_solicitudes

CARPETA_SALIDA = Path("submission")
DECIMALES = 4
PLAZO_EN_DIAS_HABILES = 15

DIAS_DE_LA_SEMANA = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def contar_dias_habiles(entrada, respuesta):
    """Días de lunes a viernes posteriores a la entrada, hasta la respuesta incluida.

    Ejemplo: entra un viernes y se responde el lunes siguiente -> 1 día hábil.

    np.busday_count(inicio, fin) cuenta los días hábiles en [inicio, fin), es
    decir, sin incluir `fin`. Por eso se suma un día a ambas fechas: así se
    excluye el día de entrada y se incluye el día de respuesta.
    """
    un_dia = pd.Timedelta(days=1)

    # busday_count necesita fechas de NumPy con precisión de días
    inicio = (entrada + un_dia).values.astype("datetime64[D]")
    fin = (respuesta + un_dia).values.astype("datetime64[D]")

    return np.busday_count(inicio, fin)


def agregar_tiempos_de_respuesta(solicitudes):
    """Agrega las columnas:

    - answered: True si la solicitud ya fue respondida.
    - calendar_days: días calendario de respuesta (vacío si está pendiente).
    - business_days: días hábiles de respuesta (vacío si está pendiente).
    - on_time: True si fue respondida en 15 días hábiles o menos.
    """
    solicitudes = solicitudes.copy()
    solicitudes["answered"] = solicitudes["out_date"].notna()

    diferencia = solicitudes["out_date"] - solicitudes["in_date"]
    solicitudes["calendar_days"] = diferencia.dt.days

    # Los días hábiles solo se calculan para las solicitudes respondidas
    respondidas = solicitudes[solicitudes["answered"]]
    solicitudes["business_days"] = np.nan
    solicitudes.loc[solicitudes["answered"], "business_days"] = contar_dias_habiles(
        respondidas["in_date"], respondidas["out_date"]
    )

    # Una solicitud pendiente no ha cumplido el plazo
    respondida_a_tiempo = solicitudes["business_days"] <= PLAZO_EN_DIAS_HABILES
    solicitudes["on_time"] = solicitudes["answered"] & respondida_a_tiempo
    return solicitudes


def construir_resumen_por_canal(solicitudes):
    """Una fila por canal, en orden alfabético."""
    filas = []
    for canal, del_canal in solicitudes.groupby("channel"):
        cantidad = len(del_canal)
        respondidas = int(del_canal["answered"].sum())

        fila = {
            "channel": canal,
            "requests": cantidad,
            "answered": respondidas,
            "pending": cantidad - respondidas,
            # median() ignora los valores vacíos (solicitudes pendientes)
            "median_business_days": del_canal["business_days"].median(),
            "on_time_rate": del_canal["on_time"].mean(),
        }
        filas.append(fila)

    return pd.DataFrame(filas)


def construir_resumen_por_anio(solicitudes):
    """Una fila por año de entrada y canal, ordenada por año y luego por canal."""
    anio_de_entrada = solicitudes["in_date"].dt.year

    filas = []
    for (anio, canal), del_grupo in solicitudes.groupby([anio_de_entrada, "channel"]):
        cantidad = len(del_grupo)
        respondidas = int(del_grupo["answered"].sum())

        fila = {
            "year": anio,
            "channel": canal,
            "requests": cantidad,
            "pending": cantidad - respondidas,
            "on_time_rate": del_grupo["on_time"].mean(),
        }
        filas.append(fila)

    return pd.DataFrame(filas)


def construir_resumen_por_dia_de_entrada(solicitudes):
    """Una fila por día de entrada, de lunes a domingo, con ambos canales juntos."""
    filas = []
    for dia in DIAS_DE_LA_SEMANA:
        del_dia = solicitudes[solicitudes["day_name"] == dia]

        fila = {
            "day_name": dia,
            "requests": len(del_dia),
            # median() ignora los valores vacíos (solicitudes pendientes)
            "median_calendar_days": del_dia["calendar_days"].median(),
            "median_business_days": del_dia["business_days"].median(),
        }
        filas.append(fila)

    return pd.DataFrame(filas)


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

    solicitudes = leer_solicitudes()
    solicitudes = agregar_tiempos_de_respuesta(solicitudes)

    resumen_por_canal = construir_resumen_por_canal(solicitudes)
    resumen_por_anio = construir_resumen_por_anio(solicitudes)
    resumen_por_dia = construir_resumen_por_dia_de_entrada(solicitudes)

    # Redondea los valores calculados para que los archivos sean legibles
    resumen_por_canal = resumen_por_canal.round(DECIMALES)
    resumen_por_anio = resumen_por_anio.round(DECIMALES)
    resumen_por_dia = resumen_por_dia.round(DECIMALES)

    # Guarda las tres tablas sin el índice de Pandas
    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
    resumen_por_canal.to_csv(CARPETA_SALIDA / "channel_summary.csv", index=False)
    resumen_por_anio.to_csv(CARPETA_SALIDA / "yearly_summary.csv", index=False)
    resumen_por_dia.to_csv(CARPETA_SALIDA / "entry_day_summary.csv", index=False)

    return resumen_por_canal, resumen_por_anio, resumen_por_dia
