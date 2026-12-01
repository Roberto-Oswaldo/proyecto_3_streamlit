# Titulo: Interfaz web de la red de transporte con Streamlit
# Autor: Roberto Oswaldo Bañuelos Gallo
# Fecha: 1 de diciembre de 2026
# Descripcion: App Streamlit: ver red, registrar tramos y rutas Dijkstra
"""Interfaz Streamlit; los datos viven en la base y los maneja db_handler."""
import html
from typing import List

import streamlit as st

import db_handler
from db_handler import (Conexion, ErrorBaseDatos, ErrorConexionBD,
                        ErrorIntegridad)
from grafos import Grafo, dijkstra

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


def comillas(texto: str) -> str:
    """Prepara un nombre para usarlo dentro de un texto DOT."""
    return '"' + texto.replace('"', "'") + '"'


def construir_dot(conexiones: List[Conexion], ruta: List[str]) -> str:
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
    nombres = {o for o, _, _ in conexiones} | {d for _, d, _ in conexiones}
    for nombre in sorted(nombres):
        if nombre in nodos_ruta:
            lineas.append(f'{comillas(nombre)} [fillcolor="{AZUL}", '
                          f'fontcolor="white", color="{AZUL}"];')
    for origen, destino, peso in conexiones:
        if frozenset((origen, destino)) in tramos_ruta:
            atributos = f'color="{AZUL}", penwidth=3.5, fontcolor="{AZUL}"'
        else:
            atributos = "penwidth=1.2"
        lineas.append(f'{comillas(origen)} -- {comillas(destino)} '
                      f'[label="{peso:g}", {atributos}];')
    lineas.append("}")
    return "\n".join(lineas)


def recargar_estado() -> None:
    """Lee la base una vez y deja la red en memoria (session_state)."""
    grafo, conexiones = db_handler.cargar_grafo()
    st.session_state.grafo = grafo
    st.session_state.conexiones = conexiones
    st.session_state.tabla = db_handler.tabla_conexiones(conexiones)


def iniciar_sesion() -> None:
    """Prepara la base y carga la red la primera vez que se abre la app."""
    try:
        db_handler.inicializar_bd()
        recargar_estado()
    except ErrorConexionBD as error:
        st.error(f"No se pudo abrir la base de datos. {error}")
        st.stop()
    except ErrorBaseDatos as error:
        st.error(f"Problema con la base de datos. {error}")
        st.stop()


def guardar_tramo(origen: str, destino: str, peso: float) -> None:
    """Valida lo capturado, lo guarda en la base y actualiza la memoria."""
    if not origen or not destino:
        st.warning("Escribe el origen y el destino del tramo.")
        return
    try:
        db_handler.registrar_conexion(origen, destino, peso)
        recargar_estado()
    except ValueError as error:
        st.warning(str(error))
    except ErrorIntegridad as error:
        st.warning(str(error))
    except ErrorConexionBD as error:
        st.error(f"No se pudo guardar. {error}")
    except ErrorBaseDatos as error:
        st.error(f"Problema con la base de datos. {error}")
    else:
        st.success(f"Tramo {origen} - {destino} guardado.")


def mostrar_ruta(grafo: Grafo, origen: str, destino: str) -> List[str]:
    """Calcula la ruta con Dijkstra, la muestra y la devuelve."""
    if origen == destino:
        st.warning("Elige un origen y un destino distintos.")
        return []
    try:
        costo, ruta = dijkstra(grafo, origen, destino)
    except KeyError as error:
        st.error(error.args[0])
        return []
    except ValueError as error:
        st.warning(str(error))
        return []
    chips = '<span class="flecha">→</span>'.join(
        f'<span class="nodo">{html.escape(n)}</span>' for n in ruta)
    with st.container(border=True):
        st.metric("Costo total minimo", f"{costo:g}")
        st.markdown(f'<div class="ruta">{chips}</div>',
                    unsafe_allow_html=True)
    return ruta


# La base solo se lee al abrir la app y despues de cada cambio
if "grafo" not in st.session_state:
    iniciar_sesion()

st.markdown(ESTILO + BANNER, unsafe_allow_html=True)

zona_metricas = st.container()
tab_ruta, tab_registro, tab_red = st.tabs(
    ["🧭 Calcular ruta", "➕ Registrar tramo", "🗺️ Ver red"])

# ---------- Registro de nuevas conexiones ----------
# Se ejecuta primero para que lo demas ya vea la red actualizada
with tab_registro:
    _, centro, _ = st.columns([1, 2, 1])
    with centro:
        with st.form("form_tramo", border=True):
            st.subheader("Nuevo tramo")
            nuevo_origen = st.text_input("Origen")
            nuevo_destino = st.text_input("Destino")
            nuevo_peso = st.number_input("Peso", min_value=0.01, step=0.5,
                                         format="%g")
            enviado = st.form_submit_button("Guardar tramo", type="primary",
                                            width="stretch")
        if enviado:
            guardar_tramo(nuevo_origen.strip(), nuevo_destino.strip(),
                          float(nuevo_peso))

grafo_actual: Grafo = st.session_state.grafo
conexiones_actuales: List[Conexion] = st.session_state.conexiones

with zona_metricas:
    m_nodos, m_tramos, m_peso = st.columns(3)
    m_nodos.metric("Nodos", len(grafo_actual.nombres))
    m_tramos.metric("Conexiones", len(conexiones_actuales))
    peso_total = sum(p for _, _, p in conexiones_actuales)
    m_peso.metric("Peso total", f"{peso_total:g}")

# ---------- Calculo de ruta optima ----------
with tab_ruta:
    ruta_resultado: List[str] = []
    col_datos, col_mapa = st.columns([1, 2])
    with col_datos:
        nombres = grafo_actual.nombres
        if len(nombres) < 2:
            st.info("Registra al menos un tramo para calcular rutas.")
        else:
            ruta_origen = st.selectbox("Nodo origen", nombres)
            ruta_destino = st.selectbox("Nodo destino", nombres, index=1)
            if st.button("Calcular ruta", type="primary", width="stretch"):
                ruta_resultado = mostrar_ruta(grafo_actual, ruta_origen,
                                              ruta_destino)
    with col_mapa:
        if not conexiones_actuales:
            st.info("No hay conexiones registradas.")
        else:
            st.graphviz_chart(
                construir_dot(conexiones_actuales, ruta_resultado),
                width="stretch")

# ---------- Visualizacion de la red ----------
with tab_red:
    if not conexiones_actuales:
        st.info("No hay conexiones registradas.")
    else:
        col_tabla, col_dibujo = st.columns([1, 2])
        with col_tabla:
            st.dataframe(st.session_state.tabla, width="stretch",
                         hide_index=True)
        with col_dibujo:
            st.graphviz_chart(construir_dot(conexiones_actuales, []),
                              width="stretch")
