from ._datos import leer_tabla


def pregunta_07():
    """
    Usando `data/tbl0.tsv`, sume los valores de la columna `c2` para cada
    categoría de la columna `c1`. Retorne una Serie de Pandas cuyo índice son
    las categorías, en orden alfabético, y cuyos valores son las sumas.

    Ejemplo del formato de la respuesta:

        c1
        A    37
        B    36
        C    27
        ...
    """

    tbl0 = leer_tabla("tbl0")

    # groupby ordena las categorías alfabéticamente
    grupos = tbl0.groupby("c1")
    suma_por_categoria = grupos["c2"].sum()

    return suma_por_categoria
