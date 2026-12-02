from pathlib import Path

import numpy as np
import pandas as pd

from ._datos import leer_campana

CARPETA_SALIDA = Path("submission")
ANIO_DE_CONTACTO = "2022"


def convertir_a_bandera(columna, valor_positivo):
    """Retorna 1 donde la columna es igual a `valor_positivo` y 0 en otro caso.

    Ejemplo: convertir_a_bandera(columna, "yes") convierte "yes" -> 1,
    y "no" o "unknown" -> 0.
    """
    es_positivo = columna == valor_positivo
    return es_positivo.astype(int)


def limpiar_job(columna):
    """Elimina los puntos y cambia los guiones por guiones bajos.

    Ejemplos: 'admin.' -> 'admin', 'blue-collar' -> 'blue_collar'
    """
    columna = columna.str.replace(".", "")
    columna = columna.str.replace("-", "_")
    return columna


def limpiar_education(columna):
    """Cambia los puntos por guiones bajos y deja 'unknown' como faltante.

    Ejemplos: 'basic.4y' -> 'basic_4y', 'unknown' -> NaN
    """
    columna = columna.str.replace(".", "_")
    columna = columna.replace("unknown", np.nan)
    return columna


def construir_fecha_de_contacto(mes, dia):
    """Construye la fecha AAAA-MM-DD a partir del mes ('may') y el día (13).

    Ejemplo: mes='may', dia=13 -> '2022-05-13'
    """
    # Primero arma un texto como '2022-may-13'
    texto = ANIO_DE_CONTACTO + "-" + mes + "-" + dia.astype(str)

    # %b reconoce la abreviatura del mes en inglés ('may', 'jun', ...)
    fecha = pd.to_datetime(texto, format="%Y-%b-%d")
    return fecha.dt.strftime("%Y-%m-%d")


def construir_tabla_client(campana):
    """Tabla con la información de cada cliente."""
    client = pd.DataFrame()
    client["client_id"] = campana["client_id"]
    client["age"] = campana["age"]
    client["job"] = limpiar_job(campana["job"])
    client["marital"] = campana["marital"]
    client["education"] = limpiar_education(campana["education"])
    client["credit_default"] = convertir_a_bandera(campana["credit_default"], "yes")
    client["mortgage"] = convertir_a_bandera(campana["mortgage"], "yes")
    return client


def construir_tabla_campaign(campana):
    """Tabla con la información de los contactos de la campaña."""
    campaign = pd.DataFrame()
    campaign["client_id"] = campana["client_id"]
    campaign["number_contacts"] = campana["number_contacts"]
    campaign["contact_duration"] = campana["contact_duration"]
    campaign["previous_campaign_contacts"] = campana["previous_campaign_contacts"]
    campaign["previous_outcome"] = convertir_a_bandera(campana["previous_outcome"], "success")
    campaign["campaign_outcome"] = convertir_a_bandera(campana["campaign_outcome"], "yes")
    campaign["last_contact_date"] = construir_fecha_de_contacto(campana["month"], campana["day"])
    return campaign


def construir_tabla_economics(campana):
    """Tabla con el contexto económico de cada cliente."""
    economics = pd.DataFrame()
    economics["client_id"] = campana["client_id"]
    economics["cons_price_idx"] = campana["cons_price_idx"]
    economics["euribor_three_months"] = campana["euribor_three_months"]
    return economics


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
    archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
    información mezclada del cliente, de la campaña y del contexto económico.
    Su tarea es leerlos directamente desde los archivos comprimidos, sin
    descomprimirlos a mano, y separarlos en tres tablas limpias.

    Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
    de Pandas y con las columnas en el orden indicado:

    1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
       `credit_default` y `mortgage`.
       - En `job`, elimine los puntos y cambie los guiones por guiones bajos.
       - En `education`, cambie los puntos por guiones bajos y deje el valor
         `unknown` como faltante.
       - En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
         en cualquier otro caso.

    2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
       `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
       `last_contact_date`.
       - En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
         cualquier otro caso.
       - En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
         cualquier otro caso.
       - Construya `last_contact_date` a partir de las columnas `month` y
         `day`, usando el año 2022 y el formato `AAAA-MM-DD`.

    3. `economics.csv`: `client_id`, `cons_price_idx` y
       `euribor_three_months`.

    La función también debe retornar las tres tablas, en el orden `client`,
    `campaign` y `economics`.

    Ejemplo del formato de `campaign.csv`:

        client_id,number_contacts,contact_duration,...,last_contact_date
        0,1,261,...,2022-05-13
        ...
    """

    campana = leer_campana()

    client = construir_tabla_client(campana)
    campaign = construir_tabla_campaign(campana)
    economics = construir_tabla_economics(campana)

    # Guarda las tres tablas sin el índice de Pandas
    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
    client.to_csv(CARPETA_SALIDA / "client.csv", index=False)
    campaign.to_csv(CARPETA_SALIDA / "campaign.csv", index=False)
    economics.to_csv(CARPETA_SALIDA / "economics.csv", index=False)

    return client, campaign, economics
