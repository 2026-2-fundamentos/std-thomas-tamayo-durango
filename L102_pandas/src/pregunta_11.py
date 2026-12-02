from ._datos import leer_tabla, unir_ordenado


def pregunta_11():
    """
    En `data/tbl1.tsv`, cada valor de la columna `c0` aparece en varias
    filas, una por cada letra de la columna `c4`. Construya un DataFrame con
    una fila por cada valor de `c0`, en orden ascendente, y las columnas `c0`
    y `c4`. En `c4`, escriba las letras de ese `c0` ordenadas alfabéticamente
    y separadas por comas.

    Ejemplo del formato de la respuesta:

            c0       c4
        0    0    b,f,g
        1    1    a,c,f
        2    2  a,c,e,f
        ...
    """

    tbl1 = leer_tabla("tbl1")

    # Para cada valor de c0, ordena sus letras y las une con ","
    grupos = tbl1.groupby("c0")
    letras_por_c0 = grupos["c4"].agg(unir_ordenado, separador=",")

    # reset_index convierte el índice c0 en una columna normal
    resultado = letras_por_c0.reset_index()
    return resultado
