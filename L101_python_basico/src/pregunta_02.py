from ._datos import leer_registros


def pregunta_02():
    """
    Cuente cuántos registros hay para cada letra de la primera columna
    (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
    alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 8), ("B", 7), ("C", 5), ...]
    """

    registros = leer_registros()

    # Cuenta cuántas veces aparece cada letra
    cantidad_por_letra = {}
    for registro in registros:
        letra = registro["letter"]
        cantidad_por_letra[letra] = cantidad_por_letra.get(letra, 0) + 1

    # Convierte a lista de tuplas (letra, cantidad) ordenada por letra
    resultado = sorted(cantidad_por_letra.items())
    return resultado
