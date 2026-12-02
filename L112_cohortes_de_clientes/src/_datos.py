"""Funciones compartidas para leer `data/sales.csv.gz`."""

import pandas as pd

RUTA_DATOS = "data/sales.csv.gz"


def leer_ordenes():
    """Lee las órdenes (una fila por orden), con `OrderDate` como fecha."""
    ordenes = pd.read_csv(RUTA_DATOS, parse_dates=["OrderDate"])
    return ordenes
