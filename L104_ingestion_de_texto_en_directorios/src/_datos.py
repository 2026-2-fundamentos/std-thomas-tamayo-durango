"""Funciones compartidas para leer las frases guardadas en carpetas.

Estructura esperada:

    data/<division>/<sentimiento>/<archivo>.txt

donde <division> es `train` o `test` y <sentimiento> es `negative`,
`neutral` o `positive`. Cada archivo contiene una sola frase.
"""

from pathlib import Path

import pandas as pd

CARPETA_DATOS = Path("data")


def leer_frases(division):
    """Lee todas las frases de una división y retorna un DataFrame.

    El DataFrame tiene las columnas:
        - "phrase": el texto de la frase, sin espacios en los extremos.
        - "target": el nombre de la carpeta de sentimiento.

    Las carpetas y los archivos se recorren en orden alfabético para que el
    resultado sea siempre el mismo.
    """
    carpeta_division = CARPETA_DATOS / division

    # Carpetas de sentimiento (negative, neutral, positive) en orden alfabético
    carpetas_sentimiento = []
    for ruta in carpeta_division.iterdir():
        if ruta.is_dir():
            carpetas_sentimiento.append(ruta)
    carpetas_sentimiento = sorted(carpetas_sentimiento)

    filas = []
    for carpeta_sentimiento in carpetas_sentimiento:
        sentimiento = carpeta_sentimiento.name

        # Solo los archivos .txt, en orden alfabético
        archivos = sorted(carpeta_sentimiento.glob("*.txt"))

        for archivo in archivos:
            frase = archivo.read_text(encoding="utf-8")
            frase = frase.strip()
            filas.append({"phrase": frase, "target": sentimiento})

    tabla = pd.DataFrame(filas, columns=["phrase", "target"])
    return tabla
