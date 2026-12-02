from pathlib import Path

import pandas as pd

from ._datos import leer_solicitudes

RUTA_SALIDA = Path("submission/solicitudes_de_credito.csv")

COLUMNAS_DE_TEXTO = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "línea_credito",
]

# Formatos de fecha que aparecen en el archivo
FORMATOS_DE_FECHA = ["%d/%m/%Y", "%Y/%m/%d"]


def limpiar_texto(columna):
    """Minúsculas y palabras separadas por un único espacio.

    Ejemplo: '  Soli-Diaria ' -> 'soli diaria'
    """
    columna = columna.str.lower()

    # Guiones y guiones bajos también separan palabras
    columna = columna.str.replace("-", " ")
    columna = columna.str.replace("_", " ")

    # Quita espacios en los extremos y deja un solo espacio entre palabras
    columna = columna.str.split().str.join(" ")
    return columna


def limpiar_estrato(columna):
    """Convierte el estrato a entero. Ejemplo: '02' -> 2"""
    return columna.astype(int)


def limpiar_comuna(columna):
    """Convierte la comuna a entero conservando los faltantes. Ejemplo: 4.0 -> 4

    El tipo "Int64" (con I mayúscula) de Pandas admite valores faltantes.
    """
    return columna.astype("Int64")


def limpiar_monto(columna):
    """Convierte el monto a entero sin símbolos ni separadores de miles.

    Ejemplo: '$ 7,800,000.00' -> 7800000
    """
    columna = columna.astype(str)
    columna = columna.str.replace("$", "")
    columna = columna.str.replace(",", "")
    columna = columna.str.strip()

    # Primero a decimal (por el ".00") y luego a entero
    columna = columna.astype(float)
    columna = columna.astype(int)
    return columna


def limpiar_fecha(columna):
    """Lleva todas las fechas al formato AAAA-MM-DD.

    Se intenta cada formato conocido; las fechas que no coinciden con un
    formato quedan vacías (NaT) y se completan con el siguiente.
    """
    fechas = pd.Series(pd.NaT, index=columna.index)

    for formato in FORMATOS_DE_FECHA:
        fechas_con_este_formato = pd.to_datetime(columna, format=formato, errors="coerce")
        fechas = fechas.fillna(fechas_con_este_formato)

    return fechas.dt.strftime("%Y-%m-%d")


def eliminar_registros_incompletos(solicitudes):
    """Elimina filas con faltantes, excepto en `comuna_ciudadano`.

    Los faltantes de `comuna_ciudadano` son parte de los datos originales.
    """
    columnas_obligatorias = []
    for columna in solicitudes.columns:
        if columna != "comuna_ciudadano":
            columnas_obligatorias.append(columna)

    return solicitudes.dropna(subset=columnas_obligatorias)


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    solicitudes = leer_solicitudes()

    # 1. Corrige los formatos. Se hace antes de buscar duplicados para que,
    #    por ejemplo, "FEMENINO" y "femenino" cuenten como el mismo valor.
    for columna in COLUMNAS_DE_TEXTO:
        solicitudes[columna] = limpiar_texto(solicitudes[columna])

    solicitudes["estrato"] = limpiar_estrato(solicitudes["estrato"])
    solicitudes["comuna_ciudadano"] = limpiar_comuna(solicitudes["comuna_ciudadano"])
    solicitudes["monto_del_credito"] = limpiar_monto(solicitudes["monto_del_credito"])
    solicitudes["fecha_de_beneficio"] = limpiar_fecha(solicitudes["fecha_de_beneficio"])

    # 2. Elimina registros incompletos y luego los duplicados
    solicitudes = eliminar_registros_incompletos(solicitudes)
    solicitudes = solicitudes.drop_duplicates()

    # 3. Guarda el resultado
    RUTA_SALIDA.parent.mkdir(parents=True, exist_ok=True)
    solicitudes.to_csv(RUTA_SALIDA, sep=";", index=False)
