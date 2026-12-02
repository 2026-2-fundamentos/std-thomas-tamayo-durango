from ._datos import leer_registros


def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """

    registros = leer_registros()

    # Cuenta cuántas veces aparece cada clave de `metrics`
    cantidad_por_clave = {}
    for registro in registros:
        for clave in registro["metrics"]:
            cantidad_por_clave[clave] = cantidad_por_clave.get(clave, 0) + 1

    # Construye un diccionario nuevo con las claves en orden alfabético
    resultado = {}
    for clave in sorted(cantidad_por_clave):
        resultado[clave] = cantidad_por_clave[clave]

    return resultado
