"""Funciones compartidas para leer `data/data.csv.gz`.

Cada línea del archivo tiene cinco columnas separadas por tabulador:

    letter  value  date        codes   metrics
    E       1      1999-02-28  b,g,f   jjj:12,bbb:3,ddd:9
"""

import csv
import gzip

RUTA_DATOS = "data/data.csv.gz"


def convertir_metricas(texto):
    """Convierte el texto 'aaa:1,bbb:2' en el diccionario {'aaa': 1, 'bbb': 2}."""
    metricas = {}
    for par in texto.split(","):
        clave, valor = par.split(":")
        metricas[clave] = int(valor)
    return metricas


def leer_registros():
    """Lee el archivo y retorna una lista de registros (diccionarios).

    Cada registro tiene las llaves:
        - "letter":  texto, por ejemplo "E"
        - "value":   entero, por ejemplo 1
        - "date":    texto con formato AAAA-MM-DD
        - "codes":   lista de letras, por ejemplo ["b", "g", "f"]
        - "metrics": diccionario, por ejemplo {"jjj": 12, "bbb": 3}
    """
    registros = []

    with gzip.open(RUTA_DATOS, "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")

        for columnas in lector:
            if not columnas:
                continue  # Ignora líneas vacías

            registro = {
                "letter": columnas[0],
                "value": int(columnas[1]),
                "date": columnas[2],
                "codes": columnas[3].split(","),
                "metrics": convertir_metricas(columnas[4]),
            }
            registros.append(registro)

    return registros
