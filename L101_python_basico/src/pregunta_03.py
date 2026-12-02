from ._datos import leer_registros


def pregunta_03():
    """
    Sume los valores de la segunda columna (`value`) para cada letra de la
    primera columna (`letter`). Retorne una lista de tuplas `(letra, suma)`
    ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 53), ("B", 36), ("C", 27), ...]
    """

    registros = leer_registros()

    # Acumula la suma de `value` para cada letra
    suma_por_letra = {}
    for registro in registros:
        letra = registro["letter"]
        suma_por_letra[letra] = suma_por_letra.get(letra, 0) + registro["value"]

    # Convierte a lista de tuplas (letra, suma) ordenada por letra
    resultado = sorted(suma_por_letra.items())
    return resultado
