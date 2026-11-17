# Titulo: Manejo de archivos CSV
# Autor: Roberto Oswaldo Bañuelos Gallo
# Fecha: 16 de noviembre de 2026
# Descripcion: Lectura y escritura de las conexiones en nodos.csv
"""Lectura y escritura del archivo nodos.csv."""
import csv
import os
from typing import Tuple

from grafo import Grafo

CARPETA: str = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_CSV: str = os.path.join(CARPETA, "nodos.csv")
ENCABEZADO = ["Origen", "Destino", "Peso"]


def guardar_arista(origen: str, destino: str, peso: float,
                   ruta: str = ARCHIVO_CSV) -> None:
    """Agrega una arista al final del CSV (modo append)."""
    nuevo = not os.path.exists(ruta) or os.path.getsize(ruta) == 0
    with open(ruta, "a", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        if nuevo:
            escritor.writerow(ENCABEZADO)
        escritor.writerow([origen, destino, peso])


def cargar_grafo(ruta: str = ARCHIVO_CSV) -> Tuple[Grafo, int]:
    """Lee el CSV fila por fila y arma el grafo.

    Las filas malas se omiten sin detener el sistema. Devuelve el grafo
    y la cantidad de filas omitidas.
    """
    grafo = Grafo()
    omitidas = 0
    try:
        with open(ruta, newline="", encoding="utf-8") as archivo:
            for fila in csv.DictReader(archivo):
                try:
                    grafo.agregar_arista(fila["Origen"].strip(),
                                         fila["Destino"].strip(),
                                         float(fila["Peso"]))
                except (KeyError, ValueError, TypeError, AttributeError):
                    omitidas += 1
    except FileNotFoundError:
        print(f"Aviso: todavia no existe '{os.path.basename(ruta)}'.")
    except (OSError, csv.Error) as error:
        print(f"Error al leer el archivo: {error}")
    return grafo, omitidas
