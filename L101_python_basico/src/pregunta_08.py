from ._datos import leer_registros


def pregunta_08():
    """
    Repita la pregunta 7, pero ahora cada lista de letras debe contener cada
    letra una sola vez y estar ordenada alfabéticamente. Retorne una lista de
    tuplas `(valor, letras)` ordenada por el valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["B", "E"]), (2, ["A", "E"]), ...]
    """

    registros = leer_registros()

    # Para cada valor, guarda las letras sin repetir (un conjunto)
    letras_por_valor = {}
    for registro in registros:
        valor = registro["value"]
        if valor not in letras_por_valor:
            letras_por_valor[valor] = set()
        letras_por_valor[valor].add(registro["letter"])

    # Construye las tuplas (valor, letras ordenadas) ordenadas por valor
    resultado = []
    for valor in sorted(letras_por_valor):
        letras_ordenadas = sorted(letras_por_valor[valor])
        resultado.append((valor, letras_ordenadas))

    return resultado
