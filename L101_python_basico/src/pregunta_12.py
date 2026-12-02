from ._datos import leer_registros


def pregunta_12():
    """
    Para cada letra de la primera columna (`letter`), sume todos los valores
    numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
    Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"A": 177, "B": 187, "C": 114, ...}
    """

    registros = leer_registros()

    # Para cada letra, suma todos los valores de sus métricas
    suma_por_letra = {}
    for registro in registros:
        letra = registro["letter"]
        suma_de_metricas = sum(registro["metrics"].values())
        suma_por_letra[letra] = suma_por_letra.get(letra, 0) + suma_de_metricas

    # Construye un diccionario nuevo con las letras en orden alfabético
    resultado = {}
    for letra in sorted(suma_por_letra):
        resultado[letra] = suma_por_letra[letra]

    return resultado
