from ._datos import leer_tabla


def pregunta_03():
    """
    Usando `data/tbl0.tsv`, cuente cuántos registros hay para cada categoría
    de la columna `c1`. Retorne una Serie de Pandas cuyo índice son las
    categorías, en orden alfabético, y cuyos valores son las cantidades.

    Ejemplo del formato de la respuesta:

        c1
        A     8
        B     7
        C     5
        ...
    """

    tbl0 = leer_tabla("tbl0")

    # Cuenta los registros de cada categoría y ordena por la categoría
    cantidad_por_categoria = tbl0["c1"].value_counts()
    cantidad_por_categoria = cantidad_por_categoria.sort_index()

    return cantidad_por_categoria
