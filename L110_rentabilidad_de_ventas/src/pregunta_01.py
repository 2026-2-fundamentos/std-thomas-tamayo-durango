from pathlib import Path

import pandas as pd

from ._datos import leer_pedidos

CARPETA_SALIDA = Path("submission")
DECIMALES = 4

# Rangos de descuento en el orden en que deben aparecer
RANGOS_DE_DESCUENTO = ["0%", "1%-5%", "6%-10%", "más de 10%"]

MINIMO_DE_LINEAS_POR_SEGMENTO = 100
CANTIDAD_DE_SEGMENTOS_PRIORITARIOS = 5


def asignar_rango_descuento(descuento):
    """Retorna el rango de un descuento expresado como proporción (0.05 = 5 %)."""
    if descuento == 0:
        return "0%"
    elif descuento <= 0.05:
        return "1%-5%"
    elif descuento <= 0.10:
        return "6%-10%"
    else:
        return "más de 10%"


def resumir_lineas(lineas):
    """Calcula las medidas de rentabilidad de un grupo de líneas de pedido.

    Retorna un diccionario con: lines, sales, profit, profit_margin,
    loss_lines, loss_line_rate y lost_profit.
    """
    cantidad_de_lineas = len(lineas)
    ventas = lineas["Sales"].sum()
    utilidad = lineas["Profit"].sum()

    # Una línea con pérdida tiene utilidad negativa
    es_perdida = lineas["Profit"] < 0
    lineas_con_perdida = int(es_perdida.sum())

    # Las pérdidas se escriben como número positivo
    utilidad_perdida = -lineas.loc[es_perdida, "Profit"].sum()

    return {
        "lines": cantidad_de_lineas,
        "sales": ventas,
        "profit": utilidad,
        "profit_margin": utilidad / ventas,
        "loss_lines": lineas_con_perdida,
        "loss_line_rate": lineas_con_perdida / cantidad_de_lineas,
        "lost_profit": utilidad_perdida,
    }


def construir_resumen_general(pedidos):
    """Una sola fila con la rentabilidad de todas las líneas."""
    resumen = resumir_lineas(pedidos)

    # La cantidad de pedidos distintos va después de `lines`
    fila = {
        "lines": resumen["lines"],
        "orders": pedidos["Order ID"].nunique(),
        "sales": resumen["sales"],
        "profit": resumen["profit"],
        "profit_margin": resumen["profit_margin"],
        "loss_lines": resumen["loss_lines"],
        "loss_line_rate": resumen["loss_line_rate"],
        "lost_profit": resumen["lost_profit"],
    }
    return pd.DataFrame([fila])


def construir_resumen_por_descuento(pedidos):
    """Una fila por rango de descuento, en el orden de RANGOS_DE_DESCUENTO."""
    rangos = pedidos["Discount"].apply(asignar_rango_descuento)

    filas = []
    for rango in RANGOS_DE_DESCUENTO:
        lineas_del_rango = pedidos[rangos == rango]
        resumen = resumir_lineas(lineas_del_rango)

        fila = {
            "discount_band": rango,
            "lines": resumen["lines"],
            "sales": resumen["sales"],
            "profit": resumen["profit"],
            "profit_margin": resumen["profit_margin"],
            "loss_line_rate": resumen["loss_line_rate"],
            "lost_profit": resumen["lost_profit"],
        }
        filas.append(fila)

    return pd.DataFrame(filas)


def construir_segmentos_prioritarios(pedidos):
    """Los segmentos segmento–categoría que más utilidad pierden."""
    filas = []
    for (segmento, categoria), lineas in pedidos.groupby(
        ["Customer Segment", "Product Category"]
    ):
        resumen = resumir_lineas(lineas)

        fila = {
            "Customer Segment": segmento,
            "Product Category": categoria,
            "lines": resumen["lines"],
            "sales": resumen["sales"],
            "profit": resumen["profit"],
            "profit_margin": resumen["profit_margin"],
            "lost_profit": resumen["lost_profit"],
        }
        filas.append(fila)

    segmentos = pd.DataFrame(filas)

    # Solo segmentos con suficientes líneas
    tiene_suficientes_lineas = segmentos["lines"] >= MINIMO_DE_LINEAS_POR_SEGMENTO
    segmentos = segmentos[tiene_suficientes_lineas]

    # Los que más utilidad pierden primero
    segmentos = segmentos.sort_values("lost_profit", ascending=False)
    segmentos = segmentos.head(CANTIDAD_DE_SEGMENTOS_PRIORITARIOS)
    segmentos = segmentos.reset_index(drop=True)
    return segmentos


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    pedidos = leer_pedidos()

    resumen_general = construir_resumen_general(pedidos)
    resumen_por_descuento = construir_resumen_por_descuento(pedidos)
    segmentos_prioritarios = construir_segmentos_prioritarios(pedidos)

    # Redondea los valores calculados para que los archivos sean legibles
    resumen_general = resumen_general.round(DECIMALES)
    resumen_por_descuento = resumen_por_descuento.round(DECIMALES)
    segmentos_prioritarios = segmentos_prioritarios.round(DECIMALES)

    # Guarda las tres tablas sin el índice de Pandas
    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
    resumen_general.to_csv(CARPETA_SALIDA / "profitability_summary.csv", index=False)
    resumen_por_descuento.to_csv(CARPETA_SALIDA / "discount_summary.csv", index=False)
    segmentos_prioritarios.to_csv(CARPETA_SALIDA / "priority_segments.csv", index=False)

    return resumen_general, resumen_por_descuento, segmentos_prioritarios
