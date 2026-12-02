import json
from pathlib import Path

from ._datos import leer_asegurados

RUTA_REPORTE = Path("submission/privacy_report.json")
RUTA_PUBLICADOS = Path("submission/insurance_published.csv")

K_MINIMO = 5
DECIMALES = 4

CUASI_IDENTIFICADORES_ORIGINALES = ["age", "sex", "bmi", "children", "region"]

ESQUEMAS = {
    "with_children": ["age_group", "sex", "bmi_group", "children_group", "region"],
    "without_children": ["age_group", "sex", "bmi_group", "region"],
}


# ---------------------------------------------------------------------------
# Generalización de los cuasi-identificadores
# ---------------------------------------------------------------------------


def agrupar_edad(edad):
    """Retorna el grupo de edad: 18-29, 30-39, 40-49 o 50-64."""
    if edad < 30:
        return "18-29"
    elif edad < 40:
        return "30-39"
    elif edad < 50:
        return "40-49"
    else:
        return "50-64"


def agrupar_bmi(bmi):
    """Retorna el grupo de índice de masa corporal."""
    if bmi < 18.5:
        return "bajo peso"
    elif bmi < 25:
        return "normal"
    elif bmi < 30:
        return "sobrepeso"
    else:
        return "obesidad"


def agrupar_hijos(hijos):
    """Retorna el grupo de número de hijos: 0, 1-2 o 3+."""
    if hijos == 0:
        return "0"
    elif hijos <= 2:
        return "1-2"
    else:
        return "3+"


def agregar_grupos(asegurados):
    """Agrega las columnas generalizadas age_group, bmi_group y children_group."""
    asegurados = asegurados.copy()
    asegurados["age_group"] = asegurados["age"].apply(agrupar_edad)
    asegurados["bmi_group"] = asegurados["bmi"].apply(agrupar_bmi)
    asegurados["children_group"] = asegurados["children"].apply(agrupar_hijos)
    return asegurados


# ---------------------------------------------------------------------------
# Medidas de privacidad
# ---------------------------------------------------------------------------


def tamano_de_clase(datos, columnas):
    """Para cada registro, retorna el tamaño de su clase de equivalencia.

    Una clase de equivalencia son los registros con los mismos valores en
    todas las `columnas`. transform("size") repite el tamaño del grupo en
    cada fila, de modo que el resultado tiene una fila por registro.
    """
    grupos = datos.groupby(columnas)
    return grupos[columnas[0]].transform("size")


def contar_clases(datos, columnas):
    """Cantidad de clases de equivalencia distintas."""
    return datos.groupby(columnas).ngroups


def evaluar_esquema(asegurados, columnas):
    """Evalúa un esquema de generalización.

    Retorna dos cosas:
        - un diccionario con las medidas del esquema.
        - los registros publicados (los de clases con al menos K_MINIMO).
    """
    # Tamaño de clase de cada registro antes de suprimir
    tamanos = tamano_de_clase(asegurados, columnas)

    # Se publican solo los registros de clases con al menos K_MINIMO registros
    se_publica = tamanos >= K_MINIMO
    publicados = asegurados[se_publica]

    # Una clase sin diversidad tiene un solo valor de `smoker`
    # (todos fuman o ninguno fuma)
    valores_de_smoker = publicados.groupby(columnas)["smoker"].transform("nunique")
    sin_diversidad = publicados[valores_de_smoker == 1]

    medidas = {
        "quasi_identifiers": columnas,
        "equivalence_classes": contar_clases(asegurados, columnas),
        "k_before_suppression": int(tamanos.min()),
        "suppressed_records": int((~se_publica).sum()),
        "published_records": len(publicados),
        "published_classes": contar_clases(publicados, columnas),
        "classes_without_smoker_diversity": contar_clases(sin_diversidad, columnas),
        "records_without_smoker_diversity": len(sin_diversidad),
    }
    return medidas, publicados


def tasa_de_fumadores(datos):
    """Proporción de registros con smoker == "yes"."""
    es_fumador = datos["smoker"] == "yes"
    return es_fumador.mean()


def guardar_reporte(reporte):
    """Escribe el reporte como JSON, creando la carpeta si no existe."""
    RUTA_REPORTE.parent.mkdir(parents=True, exist_ok=True)
    with open(RUTA_REPORTE, "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, indent=2, ensure_ascii=False)


def pregunta_01():
    """
    Una aseguradora quiere publicar datos de sus afiliados para que un grupo
    de investigación estudie el costo de los seguros, sin que nadie pueda
    reconocer a una persona. El archivo `data/insurance.csv.gz` tiene una fila
    por afiliado con su edad (`age`), sexo (`sex`), índice de masa corporal
    (`bmi`), número de hijos (`children`), si fuma (`smoker`), región
    (`region`) y el costo de su seguro (`charges`).

    El archivo no tiene nombres ni documentos, pero eso no basta: la edad, el
    sexo, el índice de masa corporal, el número de hijos y la región son
    cuasi-identificadores, porque combinados pueden señalar a una persona.
    `smoker` es el atributo sensible que se quiere proteger.

    En este laboratorio usted va a medir el riesgo de reidentificación y a
    decidir qué publicar. Use estas definiciones:

    - Una clase de equivalencia es un grupo de registros con los mismos
      valores en todos los cuasi-identificadores. Un conjunto de datos cumple
      k-anonimato si toda clase tiene al menos k registros. Use k = 5.
    - `age_group`: `18-29`, `30-39`, `40-49` o `50-64`.
    - `bmi_group`: `bajo peso` (menos de 18.5), `normal` (desde 18.5 y menos
      de 25), `sobrepeso` (desde 25 y menos de 30) u `obesidad` (30 o más).
    - `children_group`: `0`, `1-2` o `3+`.

    Evalúe dos esquemas de generalización:

    - `with_children`: `age_group`, `sex`, `bmi_group`, `children_group` y
      `region`.
    - `without_children`: `age_group`, `sex`, `bmi_group` y `region`; el
      número de hijos no se publica.

    En cada esquema, suprima (no publique) los registros de las clases con
    menos de 5 registros. Luego, entre las clases publicadas, identifique las
    que no tienen diversidad en el atributo sensible, es decir, aquellas en
    las que todos los afiliados fuman o ninguno fuma: en esas clases, saber
    que alguien pertenece a ellas revela si fuma.

    Escriba `submission/privacy_report.json` con estas claves:

    - `original_k`: el menor tamaño de clase usando los cuasi-identificadores
      originales, sin generalizar.
    - `original_unique_records`: cuántos registros son los únicos de su clase
      con los cuasi-identificadores originales.
    - `schemes`: un diccionario con una entrada por esquema (`with_children` y
      `without_children`), cada una con las claves `quasi_identifiers` (la
      lista de columnas del esquema), `equivalence_classes` (clases antes de
      suprimir), `k_before_suppression`, `suppressed_records`,
      `published_records`, `published_classes`,
      `classes_without_smoker_diversity` y
      `records_without_smoker_diversity`.
    - `selected_scheme`: el esquema que suprime menos registros.
    - `mean_charges_original` y `mean_charges_published`: el costo promedio
      de todos los afiliados y el de los registros publicados con el esquema
      seleccionado.
    - `smoker_rate_original` y `smoker_rate_published`: la proporción de
      fumadores en ambos casos.

    Escriba también `submission/insurance_published.csv`, sin el índice de
    Pandas, con los registros publicados del esquema seleccionado, en el
    mismo orden del archivo original, y las columnas del esquema seguidas de
    `smoker` y `charges`.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "original_k": 1,
          "original_unique_records": 1330,
          "schemes": {
            "with_children": {
              "quasi_identifiers": ["age_group", "sex", ...],
              "equivalence_classes": 278,
              ...
            },
            ...
          },
          ...
        }
    """

    asegurados = leer_asegurados()

    # 1. Riesgo con los cuasi-identificadores originales (sin generalizar)
    tamanos_originales = tamano_de_clase(asegurados, CUASI_IDENTIFICADORES_ORIGINALES)
    original_k = int(tamanos_originales.min())
    registros_unicos = int((tamanos_originales == 1).sum())

    # 2. Evalúa cada esquema de generalización
    asegurados = agregar_grupos(asegurados)

    medidas_por_esquema = {}
    publicados_por_esquema = {}
    for nombre, columnas in ESQUEMAS.items():
        medidas, publicados = evaluar_esquema(asegurados, columnas)
        medidas_por_esquema[nombre] = medidas
        publicados_por_esquema[nombre] = publicados

    # 3. Selecciona el esquema que suprime menos registros
    esquema_seleccionado = None
    menor_supresion = None
    for nombre, medidas in medidas_por_esquema.items():
        suprimidos = medidas["suppressed_records"]
        if menor_supresion is None or suprimidos < menor_supresion:
            menor_supresion = suprimidos
            esquema_seleccionado = nombre

    publicados = publicados_por_esquema[esquema_seleccionado]

    # 4. Arma y guarda el reporte
    reporte = {
        "original_k": original_k,
        "original_unique_records": registros_unicos,
        "schemes": medidas_por_esquema,
        "selected_scheme": esquema_seleccionado,
        "mean_charges_original": round(asegurados["charges"].mean(), DECIMALES),
        "mean_charges_published": round(publicados["charges"].mean(), DECIMALES),
        "smoker_rate_original": round(tasa_de_fumadores(asegurados), DECIMALES),
        "smoker_rate_published": round(tasa_de_fumadores(publicados), DECIMALES),
    }
    guardar_reporte(reporte)

    # 5. Guarda los registros publicados: columnas del esquema + smoker + charges.
    #    El filtro conserva el orden del archivo original.
    columnas_publicadas = ESQUEMAS[esquema_seleccionado] + ["smoker", "charges"]
    publicados[columnas_publicadas].to_csv(RUTA_PUBLICADOS, index=False)

    return reporte
