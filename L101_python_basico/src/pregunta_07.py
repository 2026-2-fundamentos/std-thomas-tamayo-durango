from ._datos import leer_registros


def pregunta_07():
    """
    Para cada valor distinto de la segunda columna (`value`), construya la
    lista de letras de la primera columna (`letter`) que aparecen con ese
    valor. Conserve las letras repetidas y el orden en que aparecen en el
    archivo. Retorne una lista de tuplas `(valor, letras)` ordenada por el
    valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["E", "B", "E"]), (2, ["A", "E"]), ...]
    """

    registros = leer_registros()

    # Para cada valor, guarda las letras en el orden en que aparecen
    letras_por_valor = {}
    for registro in registros:
        valor = registro["value"]
        if valor not in letras_por_valor:
            letras_por_valor[valor] = []
        letras_por_valor[valor].append(registro["letter"])

    # Construye las tuplas (valor, letras) ordenadas por valor
    resultado = []
    for valor in sorted(letras_por_valor):
        resultado.append((valor, letras_por_valor[valor]))

    return resultado
