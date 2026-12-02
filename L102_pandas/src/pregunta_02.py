from ._datos import leer_tabla


def pregunta_02():
    """
    ¿Cuántas columnas tiene la tabla `data/tbl0.tsv`? Retorne la cantidad
    como un número entero.

    Ejemplo del formato de la respuesta:

        4
    """

    tbl0 = leer_tabla("tbl0")

    # shape retorna (filas, columnas)
    cantidad_de_columnas = tbl0.shape[1]
    return cantidad_de_columnas
