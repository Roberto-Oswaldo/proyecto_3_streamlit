# Titulo: Persistencia de la red de transporte en SQLite
# Autor: Roberto Oswaldo Bañuelos Gallo
# Fecha: 1 de diciembre de 2026
# Descripcion: Esquema normalizado, consultas con JOIN y registro de tramos
"""Unico modulo que habla con la base de datos (sqlite3 y pandas)."""
import math
import os
import sqlite3
from contextlib import closing
from typing import List, Tuple

import pandas as pd

from grafos import Grafo

CARPETA: str = os.path.dirname(os.path.abspath(__file__))
RUTA_DB: str = os.path.join(CARPETA, "nodos.db")

Conexion = Tuple[str, str, float]

ESQUEMA: str = """
CREATE TABLE IF NOT EXISTS nodos (
    id_nodo INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre  TEXT NOT NULL UNIQUE COLLATE NOCASE
            CHECK (length(trim(nombre)) > 0)
);
CREATE TABLE IF NOT EXISTS conexiones (
    id_conexion INTEGER PRIMARY KEY AUTOINCREMENT,
    id_origen   INTEGER NOT NULL,
    id_destino  INTEGER NOT NULL,
    peso        REAL NOT NULL CHECK (peso > 0),
    FOREIGN KEY (id_origen) REFERENCES nodos (id_nodo),
    FOREIGN KEY (id_destino) REFERENCES nodos (id_nodo),
    UNIQUE (id_origen, id_destino),
    CHECK (id_origen <> id_destino)
);
"""

CONSULTA_JOIN: str = """
SELECT o.nombre, d.nombre, c.peso
FROM conexiones AS c
JOIN nodos AS o ON o.id_nodo = c.id_origen
JOIN nodos AS d ON d.id_nodo = c.id_destino
ORDER BY c.id_conexion
"""


class ErrorBaseDatos(Exception):
    """Error general al trabajar con la base de datos."""


class ErrorConexionBD(ErrorBaseDatos):
    """No se pudo abrir la base o ejecutar la operacion (archivo, bloqueo)."""


class ErrorIntegridad(ErrorBaseDatos):
    """El dato incumple una regla de la base (duplicado, peso, nodo)."""


def abrir_conexion(ruta: str = RUTA_DB) -> sqlite3.Connection:
    """Abre la base de datos con las llaves foraneas activadas."""
    conexion = sqlite3.connect(ruta)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def inicializar_bd(ruta: str = RUTA_DB) -> None:
    """Crea las tablas nodos y conexiones si todavia no existen."""
    try:
        with closing(abrir_conexion(ruta)) as conexion, conexion:
            conexion.executescript(ESQUEMA)
    except sqlite3.OperationalError as error:
        raise ErrorConexionBD(
            f"No se pudo abrir o crear la base: {error}") from error
    except sqlite3.DatabaseError as error:
        raise ErrorBaseDatos(
            f"El archivo no es una base valida: {error}") from error


def consultar_conexiones(ruta: str = RUTA_DB) -> List[Conexion]:
    """Lee todos los tramos con un JOIN para traer los nombres."""
    try:
        with closing(abrir_conexion(ruta)) as conexion:
            filas = conexion.execute(CONSULTA_JOIN).fetchall()
    except sqlite3.OperationalError as error:
        raise ErrorConexionBD(
            f"No se pudo consultar la base: {error}") from error
    except sqlite3.DatabaseError as error:
        raise ErrorBaseDatos(
            f"La base de datos esta danada: {error}") from error
    return [(str(o), str(d), float(p)) for o, d, p in filas]


def cargar_grafo(ruta: str = RUTA_DB) -> Tuple[Grafo, List[Conexion]]:
    """Arma el grafo en memoria con lo que hay en la base."""
    conexiones = consultar_conexiones(ruta)
    grafo = Grafo()
    for origen, destino, peso in conexiones:
        grafo.agregar_arista(origen, destino, peso)
    return grafo, conexiones


def tabla_conexiones(conexiones: List[Conexion]) -> pd.DataFrame:
    """Convierte los tramos en una tabla lista para mostrar en pantalla."""
    return pd.DataFrame(conexiones, columns=["Origen", "Destino", "Peso"])


def _validar_tramo(origen: str, destino: str, peso: float) -> None:
    """Revisa los datos antes de tocar la base (lanza ValueError)."""
    if not origen or not destino:
        raise ValueError("Origen y destino no pueden estar vacios.")
    if origen.lower() == destino.lower():
        raise ValueError("Origen y destino no pueden ser iguales.")
    if not math.isfinite(peso) or peso <= 0:
        raise ValueError("El peso debe ser un numero positivo.")


def registrar_conexion(origen: str, destino: str, peso: float,
                       ruta: str = RUTA_DB) -> None:
    """Guarda un tramo nuevo; crea los nodos que todavia no existan."""
    origen, destino = origen.strip(), destino.strip()
    _validar_tramo(origen, destino, peso)
    try:
        with closing(abrir_conexion(ruta)) as conexion, conexion:
            for nombre in (origen, destino):
                conexion.execute(
                    "INSERT OR IGNORE INTO nodos (nombre) VALUES (?)",
                    (nombre,))
            id_origen, id_destino = [
                conexion.execute(
                    "SELECT id_nodo FROM nodos WHERE nombre = ?",
                    (nombre,)).fetchone()[0]
                for nombre in (origen, destino)]
            inverso = conexion.execute(
                "SELECT 1 FROM conexiones "
                "WHERE id_origen = ? AND id_destino = ?",
                (id_destino, id_origen)).fetchone()
            if inverso is not None:
                raise ErrorIntegridad(
                    "Ya existe ese tramo en sentido contrario.")
            conexion.execute(
                "INSERT INTO conexiones (id_origen, id_destino, peso) "
                "VALUES (?, ?, ?)", (id_origen, id_destino, peso))
    except sqlite3.IntegrityError as error:
        raise ErrorIntegridad(
            "Ese tramo ya existe o incumple una regla de la base."
        ) from error
    except sqlite3.OperationalError as error:
        raise ErrorConexionBD(
            f"No se pudo guardar el tramo: {error}") from error
