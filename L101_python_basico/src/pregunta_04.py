from ._datos import leer_registros


def pregunta_04():
    """
    Cuente cuántos registros hay en cada mes, usando la fecha de la tercera
    columna (`date`). Represente el mes como un texto de dos dígitos y retorne
    una lista de tuplas `(mes, cantidad)` ordenada por el mes.

    Ejemplo del formato de la respuesta:

        [("01", 3), ("02", 4), ("03", 2), ...]
    """

    registros = leer_registros()

    # La fecha tiene formato AAAA-MM-DD; el mes es la segunda parte
    cantidad_por_mes = {}
    for registro in registros:
        anio, mes, dia = registro["date"].split("-")
        cantidad_por_mes[mes] = cantidad_por_mes.get(mes, 0) + 1

    # Convierte a lista de tuplas (mes, cantidad) ordenada por mes
    resultado = sorted(cantidad_por_mes.items())
    return resultado
