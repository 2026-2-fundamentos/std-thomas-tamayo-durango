from ._datos import leer_tabla


def pregunta_01():
    """
    ¿Cuántos registros tiene la tabla `data/tbl0.tsv`? Retorne la cantidad
    como un número entero.

    Ejemplo del formato de la respuesta:

        40
    """

    tbl0 = leer_tabla("tbl0")

    cantidad_de_registros = len(tbl0)
    return cantidad_de_registros
