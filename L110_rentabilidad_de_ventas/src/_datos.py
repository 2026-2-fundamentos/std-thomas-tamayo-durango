"""Funciones compartidas para leer `data/superstore_orders.csv.gz`."""

import pandas as pd

RUTA_DATOS = "data/superstore_orders.csv.gz"


def leer_pedidos():
    """Lee el archivo de líneas de pedido.

    - sep=";": las columnas están separadas por punto y coma.
    - decimal=",": los números usan coma decimal (por ejemplo, 4,56).
    - encoding="utf-8-sig": elimina la marca BOM del primer encabezado.
    """
    pedidos = pd.read_csv(RUTA_DATOS, sep=";", decimal=",", encoding="utf-8-sig")
    return pedidos
