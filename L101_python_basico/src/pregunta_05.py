from ._datos import leer_registros


def pregunta_05():
    """
    Para cada letra de la primera columna (`letter`), encuentre el valor
    máximo y el valor mínimo de la segunda columna (`value`). Retorne una lista
    de tuplas `(letra, máximo, mínimo)` ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 9, 2), ("B", 9, 1), ...]
    """

    registros = leer_registros()

    # Agrupa todos los valores de cada letra en una lista
    valores_por_letra = {}
    for registro in registros:
        letra = registro["letter"]
        if letra not in valores_por_letra:
            valores_por_letra[letra] = []
        valores_por_letra[letra].append(registro["value"])

    # Construye las tuplas (letra, máximo, mínimo) en orden alfabético
    resultado = []
    for letra in sorted(valores_por_letra):
        valores = valores_por_letra[letra]
        resultado.append((letra, max(valores), min(valores)))

    return resultado
