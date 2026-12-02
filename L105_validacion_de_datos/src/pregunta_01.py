import json
from pathlib import Path

import pandas as pd

from ._datos import leer_ventas

RUTA_REPORTE = Path("submission/data_quality_report.json")

COLUMNAS_REQUERIDAS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]

# Valores que se consideran faltantes
VALORES_FALTANTES = ["", "N/A"]

# Forma usuario@dominio.extension (sin espacios y con un solo @)
PATRON_CORREO = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


def buscar_columnas_faltantes(ventas):
    """Columnas requeridas que no están en el archivo, en orden alfabético."""
    faltantes = []
    for columna in COLUMNAS_REQUERIDAS:
        if columna not in ventas.columns:
            faltantes.append(columna)
    return sorted(faltantes)


def buscar_columnas_inesperadas(ventas):
    """Columnas del archivo que no son requeridas, en orden alfabético."""
    inesperadas = []
    for columna in ventas.columns:
        if columna not in COLUMNAS_REQUERIDAS:
            inesperadas.append(columna)
    return sorted(inesperadas)


def contar_filas_duplicadas(ventas):
    """Filas idénticas a alguna fila anterior (no cuenta la primera aparición)."""
    es_duplicada = ventas.duplicated()
    return int(es_duplicada.sum())


def contar_filas_con_supplier_id_repetido(ventas):
    """Filas cuyo supplier_id aparece más de una vez, contando todas ellas."""
    # keep=False marca todas las apariciones, incluida la primera
    es_repetido = ventas["supplier_id"].duplicated(keep=False)
    return int(es_repetido.sum())


def contar_faltantes_por_columna(ventas):
    """Cantidad de celdas vacías o con "N/A" en cada columna."""
    faltantes_por_columna = {}
    for columna in ventas.columns:
        es_faltante = ventas[columna].isin(VALORES_FALTANTES)
        faltantes_por_columna[columna] = int(es_faltante.sum())
    return faltantes_por_columna


def contar_correos_invalidos(ventas):
    """Correos que no tienen la forma usuario@dominio.extension."""
    es_valido = ventas["contact_email"].str.match(PATRON_CORREO)
    es_invalido = ~es_valido
    return int(es_invalido.sum())


def contar_unidades_invalidas(ventas):
    """Valores numéricos de `units` que no son enteros positivos.

    Los valores faltantes no se cuentan.
    """
    # Los textos que no son números quedan como NaN y se descartan
    unidades = pd.to_numeric(ventas["units"], errors="coerce")
    unidades = unidades.dropna()

    es_entero = unidades == unidades.round()
    es_positivo = unidades > 0
    es_invalida = ~(es_entero & es_positivo)

    return int(es_invalida.sum())


def listar_paises(ventas):
    """Valores distintos de `country`, tal como aparecen, en orden alfabético."""
    paises_distintos = ventas["country"].unique()
    return sorted(paises_distintos)


def guardar_reporte(reporte):
    """Escribe el reporte como JSON, creando la carpeta si no existe."""
    RUTA_REPORTE.parent.mkdir(parents=True, exist_ok=True)
    with open(RUTA_REPORTE, "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, indent=2, ensure_ascii=False)


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

    ventas = leer_ventas()

    cantidad_de_filas, cantidad_de_columnas = ventas.shape

    reporte = {
        "row_count": cantidad_de_filas,
        "column_count": cantidad_de_columnas,
        "missing_required_columns": buscar_columnas_faltantes(ventas),
        "unexpected_columns": buscar_columnas_inesperadas(ventas),
        "duplicate_row_count": contar_filas_duplicadas(ventas),
        "duplicate_supplier_id_row_count": contar_filas_con_supplier_id_repetido(ventas),
        "missing_value_count_by_column": contar_faltantes_por_columna(ventas),
        "invalid_email_count": contar_correos_invalidos(ventas),
        "invalid_unit_count": contar_unidades_invalidas(ventas),
        "country_values": listar_paises(ventas),
    }

    guardar_reporte(reporte)
    return reporte
