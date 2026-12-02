import re

import pandas as pd

from ._datos import leer_lineas_del_reporte

# Línea donde empieza un clúster, por ejemplo:
#    1     105             15,9 %          maximum power point tracking, ...
# Grupos: (número) (cantidad) (porcentaje) (inicio de las palabras clave)
PATRON_INICIO_DE_CLUSTER = re.compile(r"^\s*(\d+)\s+(\d+)\s+([\d,]+)\s*%\s*(.*)$")


def convertir_porcentaje(texto):
    """Convierte el texto '15,9' en el número 15.9."""
    texto_con_punto = texto.replace(",", ".")
    return float(texto_con_punto)


def limpiar_palabras_clave(texto):
    """Deja las palabras clave separadas por ', ' y sin espacios de más.

    Ejemplo: 'smart grid,  wind   power.' -> 'smart grid, wind power'
    """
    # Reemplaza cualquier grupo de espacios por un único espacio
    texto = re.sub(r"\s+", " ", texto)

    # Quita espacios en los extremos y el punto final, si existe
    texto = texto.strip()
    texto = texto.rstrip(".")

    # Separa por comas, limpia cada palabra clave y vuelve a unir con ", "
    palabras_clave = []
    for palabra_clave in texto.split(","):
        palabras_clave.append(palabra_clave.strip())

    return ", ".join(palabras_clave)


def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """

    clusters = []
    cluster_actual = None

    for linea in leer_lineas_del_reporte():
        # Las líneas vacías separan un clúster del siguiente
        if linea.strip() == "":
            continue

        coincidencia = PATRON_INICIO_DE_CLUSTER.match(linea)

        if coincidencia:
            # La línea empieza un clúster nuevo
            numero, cantidad, porcentaje, palabras_clave = coincidencia.groups()
            cluster_actual = {
                "cluster": int(numero),
                "cantidad_de_palabras_clave": int(cantidad),
                "porcentaje_de_palabras_clave": convertir_porcentaje(porcentaje),
                "principales_palabras_clave": palabras_clave,
            }
            clusters.append(cluster_actual)
        else:
            # La línea continúa las palabras clave del clúster actual
            cluster_actual["principales_palabras_clave"] += " " + linea.strip()

    # Limpia el texto de las palabras clave de cada clúster
    for cluster in clusters:
        texto = cluster["principales_palabras_clave"]
        cluster["principales_palabras_clave"] = limpiar_palabras_clave(texto)

    tabla = pd.DataFrame(clusters)
    return tabla
