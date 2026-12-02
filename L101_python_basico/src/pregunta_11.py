from ._datos import leer_registros


def pregunta_11():
    """
    La cuarta columna (`codes`) contiene letras minúsculas separadas por
    comas. Para cada una de esas letras, sume los valores de la segunda
    columna (`value`) de los registros en los que aparece. Retorne un
    diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"a": 122, "b": 49, "c": 91, ...}
    """

    registros = leer_registros()

    # Cada letra de `codes` acumula el `value` del registro donde aparece
    suma_por_codigo = {}
    for registro in registros:
        for codigo in registro["codes"]:
            suma_por_codigo[codigo] = suma_por_codigo.get(codigo, 0) + registro["value"]

    # Construye un diccionario nuevo con las letras en orden alfabético
    resultado = {}
    for codigo in sorted(suma_por_codigo):
        resultado[codigo] = suma_por_codigo[codigo]

    return resultado
