"""Funciones compartidas para leer `data/flights_by_carrier_day_hour.csv.gz`."""

import pandas as pd

RUTA_DATOS = "data/flights_by_carrier_day_hour.csv.gz"


def leer_vuelos():
    """Lee los vuelos agregados por año, mes, día, hora y aerolínea.

    Los conteos de vuelos vienen escritos como decimales (por ejemplo 17.0),
    pero siempre son números enteros; se convierten a int.
    """
    vuelos = pd.read_csv(RUTA_DATOS)
    vuelos["operated_flights"] = vuelos["operated_flights"].astype(int)
    vuelos["delayed_departure_15_flights"] = vuelos["delayed_departure_15_flights"].astype(int)
    return vuelos
