# Proyecto 4: Red de transporte con SQLite

Es una página web hecha con Streamlit para manejar una red de transporte.
Cada lugar es un nodo y cada tramo une dos lugares con un peso (la
distancia). Con la página puedo registrar tramos nuevos, ver todos los
tramos en una tabla y calcular la ruta más corta entre dos lugares con el
algoritmo de Dijkstra.

En los proyectos anteriores los datos se guardaban en `nodos.csv`. Ahora se
guardan en una base de datos SQLite (`nodos.db`).

## Cómo funciona

- Al abrir la página se leen los datos de la base una sola vez y se guardan
  en la memoria de la sesión.
- Cada vez que registro un tramo, se guarda en la base y la memoria se
  actualiza al momento, así que los selectores y la tabla siempre muestran
  lo último.
- Para calcular una ruta elijo origen y destino de una lista (no se escribe
  a mano, así no hay errores de dedo) y el programa muestra el camino y el
  costo total.
- La base tiene dos tablas: `nodos` (cada lugar una sola vez) y `conexiones`
  (los tramos, que apuntan a los nodos por su id). Para mostrar nombres en
  vez de ids, las consultas usan `JOIN`.
- La base no deja guardar pesos de cero o negativos, tramos repetidos,
  tramos de un lugar a sí mismo ni nombres vacíos. Si algo así llega, la
  página muestra un aviso en lugar de romperse.

## Archivos

- `app.py`: la página (no sabe nada de la base de datos).
- `db_handler.py`: todo lo de SQLite y pandas.
- `grafos.py`: las clases del grafo y el algoritmo de Dijkstra.
- `nodos.db`: la base de datos con datos de prueba.
- `requirements.txt`: las librerías y su versión.

## Herramientas

- Python 3.14
- Streamlit, pandas y flake8 (versiones en `requirements.txt`)
- SQLite con el módulo `sqlite3` de Python
- DBeaver para revisar las tablas, las llaves foráneas y los registros

## Cómo ejecutarlo

Desde la terminal, dentro de esta carpeta:

```
pip install -r requirements.txt
streamlit run app.py
```

Para revisar el estilo del código:

```
flake8 .
```

## Conclusión de la materia

en este curso de programacion aprendi muchas cosas nuevas sobre el tema como buenas practicas en programacion, aprendi sobre funciones mas a detalles, aprendi sobre github, aprendi sobre tambien como las diferentes librerias de python fue un muy buen curso y me servira para mi futuro, siento que el curso no necesita mejoras y tal cual esta muy bien 

