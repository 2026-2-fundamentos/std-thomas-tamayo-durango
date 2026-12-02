from pathlib import Path

import matplotlib

# Backend "Agg": dibuja en archivo sin abrir ventanas (necesario en pruebas)
matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402
from matplotlib.ticker import PercentFormatter  # noqa: E402

from ._datos import leer_ordenes  # noqa: E402

CARPETA_SALIDA = Path("submission")
RUTA_TABLA = CARPETA_SALIDA / "cohort_retention.csv"
RUTA_MAPA_DE_CALOR = CARPETA_SALIDA / "cohort_retention_heatmap.png"
DECIMALES = 4


def calcular_mes_de_cohorte(ordenes):
    """Para cada orden, el mes de la primera compra de su cliente.

    transform("min") repite el primer mes del cliente en cada una de sus
    órdenes, de modo que el resultado tiene una fila por orden.
    """
    return ordenes.groupby("CustomerID")["mes_de_orden"].transform("min")


def calcular_periodo(mes_de_orden, mes_de_cohorte):
    """Meses transcurridos entre el mes de la cohorte y el mes de la orden.

    Ejemplo: cohorte 2022-01 y orden 2022-03 -> 2
    """
    diferencia_de_anios = mes_de_orden.dt.year - mes_de_cohorte.dt.year
    diferencia_de_meses = mes_de_orden.dt.month - mes_de_cohorte.dt.month
    return diferencia_de_anios * 12 + diferencia_de_meses


def construir_tabla_de_retencion(ordenes):
    """Una fila por cada combinación cohorte–período observada."""
    # Clientes distintos que compraron en cada cohorte y período
    tabla = (
        ordenes.groupby(["cohort_month", "period_index"])["CustomerID"]
        .nunique()
        .reset_index()
    )
    tabla = tabla.rename(columns={"CustomerID": "active_customers"})

    # El tamaño de la cohorte son sus clientes activos en el período 0
    periodo_cero = tabla[tabla["period_index"] == 0]
    tamano_de_cada_cohorte = dict(
        zip(periodo_cero["cohort_month"], periodo_cero["active_customers"])
    )
    tabla["cohort_size"] = tabla["cohort_month"].map(tamano_de_cada_cohorte)

    tabla["retention_rate"] = tabla["active_customers"] / tabla["cohort_size"]
    tabla["retention_rate"] = tabla["retention_rate"].round(DECIMALES)

    tabla = tabla.sort_values(["cohort_month", "period_index"])
    tabla = tabla.reset_index(drop=True)
    return tabla


def dibujar_mapa_de_calor(tabla):
    """Mapa de calor de la retención: cohortes en filas, períodos en columnas.

    Los períodos que una cohorte todavía no puede observar quedan como NaN en
    la tabla pivote, y seaborn los deja en blanco (no son retención cero).
    """
    retencion = tabla.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )

    figura, ejes = plt.subplots(figsize=(9, 5.5))

    sns.heatmap(
        retencion,
        ax=ejes,
        annot=True,  # Escribe el valor en cada celda
        fmt=".0%",  # 0.26 -> 26%
        cmap="Blues",  # Un solo tono, de claro (bajo) a oscuro (alto)
        vmin=0,
        vmax=1,
        linewidths=2,  # Separación entre celdas
        linecolor="white",
        cbar_kws={"format": PercentFormatter(1.0), "label": "Tasa de retención"},
    )

    ejes.set_title("Retención de clientes por cohorte", loc="left", fontsize=13)
    ejes.set_xlabel("Meses desde la primera compra (period_index)")
    ejes.set_ylabel("Mes de la primera compra (cohort_month)")
    ejes.tick_params(axis="y", rotation=0)

    figura.tight_layout()
    figura.savefig(RUTA_MAPA_DE_CALOR, dpi=150)
    plt.close(figura)


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

    ordenes = leer_ordenes()

    # Mes de cada orden, como período mensual (por ejemplo 2022-01)
    ordenes["mes_de_orden"] = ordenes["OrderDate"].dt.to_period("M")
    mes_de_cohorte = calcular_mes_de_cohorte(ordenes)

    ordenes["period_index"] = calcular_periodo(ordenes["mes_de_orden"], mes_de_cohorte)
    ordenes["cohort_month"] = mes_de_cohorte.dt.strftime("%Y-%m")

    tabla = construir_tabla_de_retencion(ordenes)

    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(RUTA_TABLA, index=False)
    dibujar_mapa_de_calor(tabla)

    return tabla
