"""Funciones compartidas para leer `data/solicitudes_de_credito.csv.gz`."""

import pandas as pd

RUTA_DATOS = "data/solicitudes_de_credito.csv.gz"


def leer_solicitudes():
    """Lee las solicitudes de crédito.

    La primera columna del archivo es un índice que no pertenece a los datos;
    index_col=0 la usa como índice para que no quede como columna.
    """
    solicitudes = pd.read_csv(RUTA_DATOS, sep=";", index_col=0)
    return solicitudes
