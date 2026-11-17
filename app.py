# Titulo: Interfaz web de la red de transporte con Streamlit
# Autor: Roberto Oswaldo Bañuelos Gallo
# Fecha: 16 de noviembre de 2026
# Descripcion: App Streamlit: ver red, registrar tramos y rutas Dijkstra
"""Frontend Streamlit sobre grafo.py e io_handler.py (Proyecto 3)."""
import html
import os
from typing import List

import pandas as pd
import streamlit as st

from grafo import Grafo, dijkstra
from io_handler import ARCHIVO_CSV, cargar_grafo, guardar_arista

st.set_page_config(page_title="Red de transporte", page_icon="🚌",
                   layout="wide")

ESTILO = """
<style>
.banner {background: linear-gradient(120deg, #0d47a1, #42a5f5);
  padding: 1.4rem 2rem; border-radius: 16px; color: white;
  margin-bottom: 1rem; box-shadow: 0 4px 14px rgba(13,71,161,.25);}
.banner h1 {color: white; margin: 0; padding: 0; font-size: 2.2rem;}
.banner p {margin: .3rem 0 0 0; opacity: .9;}
div[data-testid="stMetric"] {background: white; border-radius: 12px;
  padding: .8rem 1.1rem; box-shadow: 0 1px 5px rgba(0,0,0,.08);}
button[data-baseweb="tab"] {font-size: 1.05rem; font-weight: 600;}
.ruta {display: flex; flex-wrap: wrap; gap: .5rem;
  align-items: center; margin: .6rem 0;}
.nodo {background: #0d47a1; color: white; padding: .35rem .9rem;
  border-radius: 999px; font-weight: 600;}
.flecha {color: #0d47a1; font-weight: 700;}
</style>
"""
BANNER = """
<div class="banner">
  <h1>🚌 Red de transporte</h1>
  <p>Consulta la red, registra tramos y encuentra la ruta más corta.</p>
</div>
"""
AZUL = "#1565c0"


def construir_tabla(grafo: Grafo) -> pd.DataFrame:
    """Arma un DataFrame con cada conexion de la red (sin repetirla)."""
    filas = []
    vistos = set()
    for nombre in grafo.nombres:
        nodo = grafo.obtener_nodo(nombre)
        if nodo is None:
            continue
        for vecino, peso in nodo.vecinos.items():
            par = frozenset((nombre, vecino))
            if par in vistos:
                continue
            vistos.add(par)
            filas.append({"Origen": nombre, "Destino": vecino,
                          "Peso": peso})
    return pd.DataFrame(filas, columns=["Origen", "Destino", "Peso"])


def comillas(texto: str) -> str:
    """Prepara un nombre para usarlo dentro de un texto DOT."""
    return '"' + texto.replace('"', "'") + '"'


def construir_dot(tabla: pd.DataFrame, ruta: List[str]) -> str:
    """Genera el dibujo de la red (formato DOT) resaltando la ruta."""
    nodos_ruta = set(ruta)
    tramos_ruta = {frozenset(par) for par in zip(ruta, ruta[1:])}
    lineas = [
        "graph G {",
        'graph [bgcolor="transparent", pad=0.3, rankdir=LR];',
        'node [shape=box, style="rounded,filled", fillcolor="#ffffff",'
        ' color="#90a4ae", fontname="Helvetica", fontsize=13];',
        'edge [color="#90a4ae", fontname="Helvetica", fontsize=11];',
    ]
    nombres = set(tabla["Origen"]) | set(tabla["Destino"])
    for nombre in sorted(nombres):
        if nombre in nodos_ruta:
            lineas.append(f'{comillas(nombre)} [fillcolor="{AZUL}", '
                          f'fontcolor="white", color="{AZUL}"];')
    for fila in tabla.itertuples():
        origen, destino = comillas(fila.Origen), comillas(fila.Destino)
        etiqueta = f"{fila.Peso:g}"
        if frozenset((fila.Origen, fila.Destino)) in tramos_ruta:
            atributos = f'color="{AZUL}", penwidth=3.5, fontcolor="{AZUL}"'
        else:
            atributos = 'penwidth=1.2'
        lineas.append(f'{origen} -- {destino} '
                      f'[label="{etiqueta}", {atributos}];')
    lineas.append("}")
    return "\n".join(lineas)


# Lectura unica del CSV: solo si el grafo aun no esta en la sesion
if "grafo" not in st.session_state:
    st.session_state.archivo_existe = os.path.exists(ARCHIVO_CSV)
    grafo_inicial, omitidas = cargar_grafo()
    st.session_state.grafo = grafo_inicial
    st.session_state.omitidas = omitidas

grafo_actual: Grafo = st.session_state.grafo

st.markdown(ESTILO + BANNER, unsafe_allow_html=True)

if not st.session_state.archivo_existe:
    st.warning("No existe nodos.csv todavia: la red empieza vacia y el "
               "archivo se creara al registrar el primer tramo.")
if st.session_state.omitidas:
    st.warning(f"Se omitieron {st.session_state.omitidas} fila(s) "
               "invalidas al leer nodos.csv.")

zona_metricas = st.container()
tab_ruta, tab_registro, tab_red = st.tabs(
    ["🧭 Calcular ruta", "➕ Registrar tramo", "🗺️ Ver red"])

# ---------- Registro de nuevas conexiones ----------
# Se ejecuta primero para que lo demas ya vea el grafo actualizado
with tab_registro:
    _, centro, _ = st.columns([1, 2, 1])
    with centro:
        with st.form("form_tramo", border=True):
            st.subheader("Nuevo tramo")
            nuevo_origen = st.text_input("Origen")
            nuevo_destino = st.text_input("Destino")
            nuevo_peso = st.text_input("Peso")
            enviado = st.form_submit_button("Guardar tramo", type="primary",
                                            width="stretch")

        if enviado:
            origen = nuevo_origen.strip()
            destino = nuevo_destino.strip()
            try:
                peso = float(nuevo_peso.replace(",", "."))
                # Se valida primero en un grafo de prueba, antes del disco
                Grafo().agregar_arista(origen, destino, peso)
                guardar_arista(origen, destino, peso)
                grafo_actual.agregar_arista(origen, destino, peso)
            except ValueError as error:
                if "could not convert" in str(error):
                    st.error("El peso debe ser un numero.")
                else:
                    st.error(str(error))
            except PermissionError:
                st.error("No hay permiso para escribir en nodos.csv.")
            except OSError:
                st.error("No se pudo guardar en nodos.csv.")
            else:
                st.success(f"Tramo {origen} - {destino} guardado.")

tabla = construir_tabla(grafo_actual)

with zona_metricas:
    m_nodos, m_tramos, m_peso = st.columns(3)
    m_nodos.metric("Nodos", len(grafo_actual.nombres))
    m_tramos.metric("Conexiones", len(tabla))
    m_peso.metric("Peso total", f"{tabla['Peso'].sum():g}")

# ---------- Calculo de ruta optima ----------
with tab_ruta:
    ruta_resultado: List[str] = []
    col_datos, col_mapa = st.columns([1, 2])
    with col_datos:
        ruta_origen = st.text_input("Nodo origen", key="ruta_origen")
        ruta_destino = st.text_input("Nodo destino", key="ruta_destino")

        with st.expander("Ver nodos disponibles"):
            if grafo_actual.nombres:
                st.write(", ".join(grafo_actual.nombres))
            else:
                st.write("La red todavia no tiene nodos.")

        calcular = st.button("Calcular ruta", type="primary",
                             width="stretch")
        if calcular:
            if not ruta_origen.strip() or not ruta_destino.strip():
                st.warning("Escribe el nodo origen y el nodo destino.")
            else:
                try:
                    costo, ruta_resultado = dijkstra(
                        grafo_actual, ruta_origen.strip(),
                        ruta_destino.strip())
                except KeyError as error:
                    st.error(error.args[0])
                except ValueError as error:
                    st.warning(str(error))
                else:
                    chips = '<span class="flecha">→</span>'.join(
                        f'<span class="nodo">{html.escape(n)}</span>'
                        for n in ruta_resultado)
                    with st.container(border=True):
                        st.metric("Costo total minimo", f"{costo:g}")
                        st.markdown(f'<div class="ruta">{chips}</div>',
                                    unsafe_allow_html=True)
    with col_mapa:
        if tabla.empty:
            st.info("No hay conexiones registradas.")
        else:
            st.graphviz_chart(construir_dot(tabla, ruta_resultado),
                              width="stretch")

# ---------- Visualizacion de la red ----------
with tab_red:
    if tabla.empty:
        st.info("No hay conexiones registradas.")
    else:
        col_tabla, col_dibujo = st.columns([1, 2])
        with col_tabla:
            st.dataframe(tabla, width="stretch", hide_index=True)
        with col_dibujo:
            st.graphviz_chart(construir_dot(tabla, []), width="stretch")
