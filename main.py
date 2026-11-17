# Titulo: Menu de consola de la red de transporte
# Autor: Roberto Oswaldo Bañuelos Gallo
# Fecha: 16 de noviembre de 2026
# Descripcion: Captura aristas, las guarda en CSV y calcula Dijkstra
"""Script principal: captura de aristas, persistencia y Dijkstra."""
import math

from grafo import dijkstra
from io_handler import ARCHIVO_CSV, cargar_grafo, guardar_arista

MENU = """
=== Red de transporte ===
1. Agregar arista (origen, destino, peso)
2. Calcular ruta mas corta (Dijkstra)
3. Salir
"""


def pedir_texto(mensaje: str) -> str:
    """Pide un texto no vacio y vuelve a preguntar si esta vacio."""
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("Error: este campo no puede quedar vacio.")


def pedir_peso(mensaje: str) -> float:
    """Pide un peso valido (numero no negativo) hasta que lo sea."""
    while True:
        try:
            peso = float(input(mensaje).strip())
            if not math.isfinite(peso) or peso < 0:
                raise ValueError("el peso no puede ser negativo")
        except ValueError as error:
            print(f"Error: peso invalido, escribe un numero positivo "
                  f"(ejemplo: 4 o 2.5). Detalle: {error}")
            continue
        return peso


def opcion_agregar() -> None:
    """Captura una arista, la valida y la guarda en nodos.csv."""
    origen = pedir_texto("Nodo origen: ")
    destino = pedir_texto("Nodo destino: ")
    if origen == destino:
        print("Error: origen y destino no pueden ser iguales.")
        return
    peso = pedir_peso("Peso: ")
    try:
        guardar_arista(origen, destino, peso)
    except OSError as error:
        print(f"Error al guardar: {error}")
        return
    print(f"Guardado: {origen} -> {destino} (peso {peso:g})")


def opcion_dijkstra() -> None:
    """Carga el grafo desde el CSV y muestra la ruta mas corta."""
    grafo, omitidas = cargar_grafo()
    if omitidas:
        print(f"Aviso: se omitieron {omitidas} filas invalidas.")
    if not grafo.nombres:
        print("La red esta vacia. Agrega aristas primero.")
        return
    print("Nodos disponibles:", ", ".join(grafo.nombres))
    inicio = pedir_texto("Nodo de inicio: ")
    fin = pedir_texto("Nodo de destino: ")
    try:
        peso_total, ruta = dijkstra(grafo, inicio, fin)
    except (KeyError, ValueError) as error:
        print(f"Error: {error}")
        return
    print("Ruta mas corta:", " -> ".join(ruta))
    print(f"Peso total: {peso_total:g}")


def main() -> None:
    """Ciclo principal del menu."""
    print(f"Archivo de datos: {ARCHIVO_CSV}")
    try:
        while True:
            print(MENU)
            opcion = input("Opcion: ").strip()
            if opcion == "1":
                opcion_agregar()
            elif opcion == "2":
                opcion_dijkstra()
            elif opcion == "3":
                break
            else:
                print("Error: elige 1, 2 o 3.")
    except (KeyboardInterrupt, EOFError):
        print()
    print("Hasta luego.")


if __name__ == "__main__":
    main()
