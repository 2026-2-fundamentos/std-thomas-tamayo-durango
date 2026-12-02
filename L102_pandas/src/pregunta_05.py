from ._datos import leer_tabla


def pregunta_05():
    """
    Usando `data/tbl0.tsv`, encuentre el valor máximo de la columna `c2` para
    cada categoría de la columna `c1`. Retorne una Serie de Pandas cuyo índice
    son las categorías, en orden alfabético, y cuyos valores son los máximos.

    Ejemplo del formato de la respuesta:

        c1
        A    9
        B    9
        C    9
        ...
    """

    tbl0 = leer_tabla("tbl0")

    # groupby ordena las categorías alfabéticamente
    grupos = tbl0.groupby("c1")
    maximo_por_categoria = grupos["c2"].max()

    return maximo_por_categoria
