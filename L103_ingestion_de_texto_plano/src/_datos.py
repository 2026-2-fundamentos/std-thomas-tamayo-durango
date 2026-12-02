"""Funciones compartidas para leer `data/clusters_report.txt`."""

RUTA_REPORTE = "data/clusters_report.txt"

# Las primeras 4 líneas son el encabezado del reporte (títulos y guiones)
LINEAS_DE_ENCABEZADO = 4


def leer_lineas_del_reporte():
    """Retorna las líneas del reporte, sin el encabezado."""
    with open(RUTA_REPORTE, encoding="utf-8") as archivo:
        lineas = archivo.readlines()

    return lineas[LINEAS_DE_ENCABEZADO:]
