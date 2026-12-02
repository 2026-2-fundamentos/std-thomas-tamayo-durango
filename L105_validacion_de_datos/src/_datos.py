"""Funciones compartidas para leer `data/ventas.csv.gz` sin modificar sus valores."""

import pandas as pd

RUTA_DATOS = "data/ventas.csv.gz"


def normalizar_encabezado(nombre):
    """Normaliza un encabezado: sin BOM, sin espacios en los extremos,
    en minúsculas y con `_` en lugar de espacios internos.

    Ejemplo: '\\ufeff Supplier ID ' -> 'supplier_id'
    """
    nombre = nombre.replace("﻿", "")  # Quita la marca BOM
    nombre = nombre.strip()
    nombre = nombre.lower()
    nombre = nombre.replace(" ", "_")
    return nombre


def leer_ventas():
    """Lee el archivo de ventas con todos sus valores como texto.

    - dtype=str: ningún valor se convierte a número o fecha.
    - keep_default_na=False: las celdas vacías y "N/A" se conservan como
      texto, en lugar de convertirse en NaN.

    Solo se normalizan los nombres de las columnas.
    """
    ventas = pd.read_csv(RUTA_DATOS, dtype=str, keep_default_na=False)

    nombres_normalizados = []
    for nombre in ventas.columns:
        nombres_normalizados.append(normalizar_encabezado(nombre))
    ventas.columns = nombres_normalizados

    return ventas
