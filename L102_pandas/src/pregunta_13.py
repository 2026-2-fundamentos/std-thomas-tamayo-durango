import pandas as pd

from ._datos import leer_tabla


def pregunta_13():
    """
    Combine las tablas `data/tbl0.tsv` y `data/tbl2.tsv` usando la columna
    `c0`, que ambas comparten. Luego, sume los valores de la columna `c5b`
    para cada categoría de la columna `c1`. Retorne una Serie de Pandas cuyo
    índice son las categorías, en orden alfabético, y cuyos valores son las
    sumas.

    Ejemplo del formato de la respuesta:

        c1
        A    146
        B    134
        C     81
        ...
    """

    tbl0 = leer_tabla("tbl0")
    tbl2 = leer_tabla("tbl2")

    # Combina ambas tablas usando la columna compartida c0
    tabla_combinada = pd.merge(tbl0, tbl2, on="c0")

    # Suma c5b para cada categoría de c1
    grupos = tabla_combinada.groupby("c1")
    suma_por_categoria = grupos["c5b"].sum()

    return suma_por_categoria
