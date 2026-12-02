"""Funciones compartidas para leer las tablas de `data/`."""

import pandas as pd


def leer_tabla(nombre):
    """Lee el archivo `data/<nombre>.tsv` (separado por tabuladores) como DataFrame.

    Ejemplo: leer_tabla("tbl0") lee `data/tbl0.tsv`.
    """
    ruta = f"data/{nombre}.tsv"
    tabla = pd.read_csv(ruta, sep="\t")
    return tabla


def unir_ordenado(valores, separador):
    """Ordena los valores, los convierte a texto y los une con el separador.

    Ejemplo: unir_ordenado([3, 1, 2], ":") retorna "1:2:3".
    """
    valores_ordenados = sorted(valores)
    textos = [str(valor) for valor in valores_ordenados]
    return separador.join(textos)
