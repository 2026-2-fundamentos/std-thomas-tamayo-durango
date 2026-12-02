from ._datos import leer_tabla


def pregunta_04():
    """
    Usando `data/tbl0.tsv`, calcule el promedio de la columna `c2` para cada
    categoría de la columna `c1`. Retorne una Serie de Pandas cuyo índice son
    las categorías, en orden alfabético, y cuyos valores son los promedios.

    Ejemplo del formato de la respuesta:

        c1
        A    4.6250
        B    5.1429
        C    5.4000
        ...
    """

    tbl0 = leer_tabla("tbl0")

    # groupby ordena las categorías alfabéticamente
    grupos = tbl0.groupby("c1")
    promedio_por_categoria = grupos["c2"].mean()

    return promedio_por_categoria
