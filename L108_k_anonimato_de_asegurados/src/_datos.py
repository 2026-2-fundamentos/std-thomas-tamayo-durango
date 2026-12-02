"""Funciones compartidas para leer `data/insurance.csv.gz`."""

import pandas as pd

RUTA_DATOS = "data/insurance.csv.gz"


def leer_asegurados():
    """Lee el archivo de afiliados (una fila por afiliado)."""
    asegurados = pd.read_csv(RUTA_DATOS)
    return asegurados
