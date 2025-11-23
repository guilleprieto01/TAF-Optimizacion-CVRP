# app.py

import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

# importamos nuestros modulos internos
from solver import solve_cvrp 
from data_handler import get_sample_data, load_uploaded_data

# --- Configuracion de la pagina (Web App) ---
st.set_page_config(page_title="Optimizador de Rutas CVRP", layout="wide")
st.title("Sistema Logistico Optimizador de Rutas (TAF)")

# --- Funciones Auxiliares (Callbacks) ---
def reset_solver():
    """Funcion para resetear el estado del solver cuando cambian los datos"""
    st.session_state['run_solver'] = False

# --- Sidebar para configuracion ---
st.sidebar.header("Parametros del Problema")
NUM_VEHICLES = st.sidebar.slider("Numero de Vehiculos disponibles", 1, 20, 4)
VEHICLE_CAPACITY = st.sidebar.number_input("Capacidad por Vehiculo (kg)", value=15, step=1)
st.sidebar.markdown("---")

# Inicializamos el estado de la sesion para los datos
if 'df_data' not in st.session_state:
    st.session_state['df_data'] = pd.DataFrame()
if 'run_solver' not in st.session_state:
    st.session_state['run_solver'] = False

# --- Manejo de la carga de datos (CORREGIDO) ---
# Agregamos on_change=reset_solver para que solo resetee si CAMBIAS el archivo
uploaded_file = st.sidebar.file_uploader(
    "1. Subir Excel/CSV de Pedidos", 
    type=["csv", "xlsx"], 
    on_change=reset_solver
)

if uploaded_file:
    # Cargamos los datos siempre que el archivo este presente
    st.session_state['df_data'] = load_uploaded_data(uploaded_file)
    # ¡IMPORTANTE! Quitamos la linea que reseteaba el solver aqui.
    # El reset ahora lo maneja el 'on_change' de arriba.

elif st.sidebar.button("2. Usar Datos de Ejemplo"):
    st.session_state['df_data'] = get_sample_data()
    reset_solver()

# --- Logica Principal ---
if not st.session_state['df_data'].empty:
    df_data = st.session_state['df_data']
    
    # --- TABLERO DE CONTROL (Métricas) ---
    st.subheader("1. Tablero de Control y Datos")
    
    total_demand = int(df_data['Demanda'].sum())
    total_capacity = NUM_VEHICLES * int(VEHICLE_CAPACITY)
    balance = total_capacity - total_demand
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Demanda Total (kg)", f"{total_demand} kg")
    m2.metric("Capacidad Flota (kg)", f"{total_capacity} kg")
    
    if balance >= 0:
        m3.metric("Estado de Flota", "SUFICIENTE", f"{balance} kg libres", delta_color="normal")
    else:
        m3.metric("Estado de Flota", "INSUFICIENTE", f"{balance} kg faltantes", delta_color="inverse")
        st.error(f"⚠️ ATENCION: La demanda supera la capacidad por {abs(balance)} kg. El optimizador no encontrará solución.")
    
    st.markdown("---")
    # -------------------------------------------
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.dataframe(df_data, height=300)
    with col2:
        st.info(f"Configuracion Actual: {NUM_VEHICLES} vehiculos | Capacidad indiv.: {VEHICLE_CAPACITY} kg")
        
        # Boton para activar el calculo
        if st.button("Optimizar Rutas", key='solve_btn'):
            st.session_state['run_solver'] = True
    
    # --- 2. Ejecucion y Resultados ---
    if st.session_state['run_solver']:
        
        # Validacion extra antes de llamar al solver
        if total_capacity < total_demand:
             st.error("No es posible optimizar: Capacidad insuficiente.")
        else:
            with st.spinner('Calculando rutas optimas con OR-Tools...'):
                df_routes, total_distance = solve_cvrp(df_data, NUM_VEHICLES, VEHICLE_CAPACITY)

            if df_routes is not None:
                st.subheader("2. Solucion Optima Encontrada")
                st.success(f"Distancia total minima: {total_distance:.2f} km")
                
                # Formato de tabla de rutas
                df_routes['ruta_display'] = df_routes['ruta'].apply(lambda x: ' -> '.join(x))
                st.dataframe(df_routes[['vehiculo', 'ruta_display', 'distancia_km', 'carga_total']])
                
                # Mapa (Visualizacion)
                st.subheader("3. Visualizacion de Rutas")
                
                m = folium.Map(location=[df_data.iloc[0]['Lat'], df_data.iloc[0]['Lon']], zoom_start=13)
                # Paleta de colores ampliada
                colors = [
                    '#e6194B', '#3cb44b', '#ffe119', '#4363d8', '#f58231', 
                    '#911eb4', '#42d4f4', '#f032e6', '#bfef45', '#fabed4', 
                    '#469990', '#dcbeff', '#9A6324', '#fffac8', '#800000', 
                    '#aaffc3', '#808000', '#ffd8b1', '#000075', '#a9a9a9'
                ]

                # Marcadores y Lineas
                for _, route_row in df_routes.iterrows():
                    route_names = route_row['ruta']
                    route_coords = []
                    
                    for name in route_names:
                        coords = df_data[df_data['Nombre'] == name][['Lat', 'Lon']].values[0]
                        route_coords.append(coords.tolist())

                    # Lineas (Polilineas)
                    folium.PolyLine(
                        route_coords, 
                        color=colors[(route_row['vehiculo'] - 1) % len(colors)], 
                        weight=5, 
                        opacity=0.8,
                        tooltip=f"Vehiculo {route_row['vehiculo']} | Carga: {route_row['carga_total']}kg"
                    ).add_to(m)

                # Marcadores de Puntos
                for index, row in df_data.iterrows():
                    is_depot = index == 0
                    icon_name = "home" if is_depot else "truck"
                    icon_color = "black" if is_depot else "blue"
                    
                    folium.Marker(
                        [row['Lat'], row['Lon']], 
                        popup=f"<b>{row['Nombre']}</b><br>Demanda: {row['Demanda']} kg",
                        icon=folium.Icon(color=icon_color, icon=icon_name, prefix='fa')
                    ).add_to(m)

                st_folium(m, width=900, height=600)

            else:
                st.error("No se encontro una solucion factible. Intenta aumentar el numero de vehiculos o su capacidad.")

else:
    st.info("Utilice el boton 'Usar Datos de Ejemplo' o suba un archivo para comenzar.")