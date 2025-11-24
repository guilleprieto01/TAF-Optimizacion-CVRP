# TAF: Optimizador de Rutas Logísticas (CVRP)

## Trabajo de Aplicación Final - Optimización de Rutas de Última Milla

Este repositorio contiene el código fuente de un **Prototipo Funcional** desarrollado para resolver el **Problema de Enrutamiento de Vehículos con Capacidad (Capacitated Vehicle Routing Problem - CVRP)**. El objetivo principal es la minimización de la **distancia total recorrida** por la flota de vehículos, respetando la estricta **restricción de capacidad de carga** de cada unidad.

---

## Stack Tecnológico

El prototipo se basa en las siguientes tecnologías:

- **Interfaz (Web App):** **Streamlit**. Permite la interacción del usuario para ajustar los parámetros (NUM_VEHICLES, VEHICLE_CAPACITY) y visualizar métricas.
    
- **Solver (Motor):** **OR-Tools** (Google Optimization Tools). Implementa y resuelve el modelo CVRP utilizando heurísticas de alto rendimiento.
    
- **Geolocalización:** **Geopy**. Calcula las distancias geodésicas (reales) entre todos los puntos Lat/Lon para crear la matriz de costos.
    
- **Visualización:** **Folium / Streamlit-Folium**. Genera el mapa interactivo para mostrar gráficamente las rutas óptimas, codificadas por color por vehículo.
    

---

## Cómo Ejecutar el Prototipo Localmente

Sigue estos pasos para levantar la aplicación en tu máquina:

### 1. Clonar e Instalar Dependencias

Asegúrate de tener Python instalado. Las librerías necesarias están en `requirements.txt`:

Bash

```
# 1. Clonar (si usaste Git) o descargar el repositorio
git clone [https://docs.github.com/es/repositories/creating-and-managing-repositories/quickstart-for-repositories](https://docs.github.com/es/repositories/creating-and-managing-repositories/quickstart-for-repositories)
cd TAF_VRP

# 2. Instalar las dependencias
pip install -r requirements.txt
```

### 2. Estructura de Datos de Entrada (Requerida)

La aplicación carga datos desde archivos **CSV** o **Excel**. La estructura es **crucial** para el funcionamiento del solver.

|**Columna**|**Tipo de Dato**|**Descripción**|**Requisito Clave**|
|---|---|---|---|
|**Nombre**|`string`|Identificador del punto (Ej. 'Deposito', 'Cliente A').||
|**Lat**|`float`|Latitud del punto (Coordenada Y).||
|**Lon**|`float`|Longitud del punto (Coordenada X).||
|**Demanda**|`integer`|Carga requerida por el punto (en kg, cajas, etc.).|**Fila 0 (Depósito) debe tener Demanda = 0.**|

> **Requisito Clave:** La **Fila 0** del archivo debe ser el **Depósito** y su columna **Demanda** debe ser **0**.

### 3. Iniciar la Aplicación Web

Ejecuta la Web App desde la terminal utilizando Streamlit:

Bash

```
streamlit run app.py
```

Esto abrirá la aplicación en tu navegador predeterminado (típicamente en `http://localhost:8501`).

---

## ⚙️ Análisis y Uso

- **Parámetros:** La barra lateral permite ajustar el **número de vehículos** (`NUM_VEHICLES`) y la **capacidad máxima** de cada uno (`VEHICLE_CAPACITY`).
    
- **Factibilidad:** El tablero de control verifica automáticamente si la **Demanda Total** es cubierta por la **Capacidad Total** de la flota. Si no es factible, la aplicación emite una **alerta**.
    
- **Solución:** Los resultados muestran la **Distancia Total Mínima** y desglosan la ruta, distancia y carga total para cada vehículo utilizado.
