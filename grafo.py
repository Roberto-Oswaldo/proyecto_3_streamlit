# Titulo: Grafo y algoritmo de Dijkstra
# Autor: Roberto Oswaldo Bañuelos Gallo
# Fecha: 16 de noviembre de 2026
# Descripcion: Clases Nodo y Grafo y calculo de ruta minima con Dijkstra
"""Clases del grafo (Nodo, Grafo) y algoritmo de Dijkstra."""
import heapq
import math
from typing import Dict, List, Optional, Tuple


class Nodo:
    """Punto de la red de transporte con sus conexiones directas."""

    def __init__(self, nombre: str) -> None:
        """Crea un nodo sin vecinos."""
        self.nombre: str = nombre
        self.vecinos: Dict[str, float] = {}

    def conectar(self, otro: "Nodo", peso: float) -> None:
        """Agrega una conexion hacia otro nodo con su peso."""
        self.vecinos[otro.nombre] = peso


class Grafo:
    """Red de transporte: conjunto de nodos conectados con pesos."""

    def __init__(self) -> None:
        """Crea un grafo vacio."""
        self._nodos: Dict[str, Nodo] = {}

    @property
    def nombres(self) -> List[str]:
        """Nombres de los nodos, en orden alfabetico."""
        return sorted(self._nodos)

    def obtener_nodo(self, nombre: str) -> Optional[Nodo]:
        """Devuelve el nodo con ese nombre, o None si no existe."""
        return self._nodos.get(nombre)

    def agregar_arista(self, origen: str, destino: str,
                       peso: float) -> None:
        """Conecta dos nodos en ambos sentidos, creandolos si hace falta."""
        if not origen or not destino:
            raise ValueError("Los nombres de nodo no pueden estar vacios.")
        if origen == destino:
            raise ValueError("Origen y destino no pueden ser iguales.")
        if not math.isfinite(peso) or peso < 0:
            raise ValueError("El peso debe ser un numero no negativo.")
        nodo_a = self._nodos.setdefault(origen, Nodo(origen))
        nodo_b = self._nodos.setdefault(destino, Nodo(destino))
        nodo_a.conectar(nodo_b, peso)
        nodo_b.conectar(nodo_a, peso)


def dijkstra(grafo: Grafo, origen: str,
             destino: str) -> Tuple[float, List[str]]:
    """Calcula la ruta mas corta y su peso total entre dos nodos."""
    if grafo.obtener_nodo(origen) is None:
        raise KeyError(f"El nodo '{origen}' no existe en la red.")
    if grafo.obtener_nodo(destino) is None:
        raise KeyError(f"El nodo '{destino}' no existe en la red.")

    distancia: Dict[str, float] = {n: math.inf for n in grafo.nombres}
    previo: Dict[str, Optional[str]] = {n: None for n in grafo.nombres}
    distancia[origen] = 0.0
    cola: List[Tuple[float, str]] = [(0.0, origen)]

    while cola:
        peso_actual, nombre = heapq.heappop(cola)
        if peso_actual > distancia[nombre]:
            continue
        nodo = grafo.obtener_nodo(nombre)
        if nodo is None:
            continue
        for vecino, peso in nodo.vecinos.items():
            nuevo = peso_actual + peso
            if nuevo < distancia[vecino]:
                distancia[vecino] = nuevo
                previo[vecino] = nombre
                heapq.heappush(cola, (nuevo, vecino))

    if math.isinf(distancia[destino]):
        raise ValueError("No existe ruta entre esos dos nodos.")

    ruta: List[str] = []
    actual: Optional[str] = destino
    while actual is not None:
        ruta.append(actual)
        actual = previo[actual]
    ruta.reverse()
    return distancia[destino], ruta
