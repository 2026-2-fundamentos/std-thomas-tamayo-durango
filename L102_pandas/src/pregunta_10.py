from ._datos import leer_tabla, unir_ordenado


def pregunta_10():
    """
    Usando `data/tbl0.tsv`, construya para cada categoría de la columna `c1`
    un texto con todos sus valores de la columna `c2`, ordenados de menor a
    mayor y separados por `:`. Retorne un DataFrame cuyo índice son las
    categorías, en orden alfabético, con una única columna llamada `c2`.

    Ejemplo del formato de la respuesta:

                           c2
        c1
        A     1:1:2:3:6:7:8:9
        B       1:3:4:5:6:8:9
        C           0:5:6:7:9
        ...
    """

    tbl0 = leer_tabla("tbl0")

    # Para cada categoría, ordena sus valores de c2 y los une con ":"
    grupos = tbl0.groupby("c1")
    textos_por_categoria = grupos["c2"].agg(unir_ordenado, separador=":")

    # Convierte la Serie en un DataFrame con una única columna "c2"
    resultado = textos_por_categoria.to_frame()
    return resultado
