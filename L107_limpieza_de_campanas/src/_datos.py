"""Funciones compartidas para leer los archivos de la campaña bancaria."""

import glob

import pandas as pd

PATRON_ARCHIVOS = "data/bank-marketing-campaing-*.csv.gz"


def leer_campana():
    """Lee los diez archivos comprimidos y los une en un solo DataFrame.

    Pandas lee los `.csv.gz` directamente, sin descomprimirlos a mano.
    La primera columna de cada archivo es un índice sin nombre que no
    pertenece a los datos; index_col=0 evita que quede como columna.
    """
    rutas = sorted(glob.glob(PATRON_ARCHIVOS))

    partes = []
    for ruta in rutas:
        parte = pd.read_csv(ruta, index_col=0)
        partes.append(parte)

    # ignore_index=True crea un índice nuevo 0, 1, 2, ... para la tabla unida
    campana = pd.concat(partes, ignore_index=True)

    campana = campana.sort_values("client_id")
    campana = campana.reset_index(drop=True)
    return campana
