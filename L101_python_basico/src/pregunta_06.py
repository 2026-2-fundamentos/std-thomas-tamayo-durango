from ._datos import leer_registros


def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """

    registros = leer_registros()

    # Agrupa todos los valores que aparecen para cada clave de `metrics`
    valores_por_clave = {}
    for registro in registros:
        for clave, valor in registro["metrics"].items():
            if clave not in valores_por_clave:
                valores_por_clave[clave] = []
            valores_por_clave[clave].append(valor)

    # Construye las tuplas (clave, mínimo, máximo) en orden alfabético
    resultado = []
    for clave in sorted(valores_por_clave):
        valores = valores_por_clave[clave]
        resultado.append((clave, min(valores), max(valores)))

    return resultado
