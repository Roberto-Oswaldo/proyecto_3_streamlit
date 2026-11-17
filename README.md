# Proyecto 3: Interfaz Web con Streamlit

Aplicación web en Streamlit para una red de transporte. Permite ver la red
en una tabla, registrar nuevos tramos en `nodos.csv` y calcular la ruta más
corta con Dijkstra. Usa el backend del Proyecto 2 (`grafo.py` e
`io_handler.py`).

## Cómo ejecutarlo

Desde la terminal, dentro de esta carpeta:

```
pip install -r requirements.txt
streamlit run app.py
```

La versión de consola del Proyecto 2 sigue disponible con
`python main.py`. Para revisar el estilo:

```
flake8 .
```

## Archivos

- `app.py`: interfaz visual en Streamlit (pestañas: Calcular ruta,
  Registrar tramo y Ver red).
- `main.py`: menú de consola del Proyecto 2.
- `grafo.py`: clases `Nodo` y `Grafo`, y la función `dijkstra`.
- `io_handler.py`: lectura y escritura de `nodos.csv`.
- `nodos.csv`: datos de la red (`Origen,Destino,Peso`).
- `requirements.txt`: dependencias del proyecto.

## Notas

- El grafo se lee del CSV una sola vez por sesión (`st.session_state`) y
  cada tramo nuevo se guarda en el archivo y en memoria.
- Las conexiones son bidireccionales.
- Los pesos deben ser números no negativos.
- Los errores (peso inválido, nodo inexistente, falta de permisos) se
  muestran como avisos en pantalla, sin tracebacks.
- Las filas dañadas del CSV se omiten y la app avisa cuántas fueron.
