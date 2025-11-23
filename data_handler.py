# data_handler.py

import pandas as pd
import streamlit as st 

def get_sample_data():
    # crea un dataframe con datos de ejemplo para iniciar el prototipo
    data = {
        'Lat': [-34.6037, -34.6090, -34.5950, -34.5800, -34.6200, -34.6100], 
        'Lon': [-58.3816, -58.3900, -58.3700, -58.4000, -58.3750, -58.4200],
        'Demanda': [0, 5, 3, 6, 2, 4], # 0 es el deposito
        'Nombre': ['Deposito', 'Cliente A', 'Cliente B', 'Cliente C', 'Cliente D', 'Cliente E']
    }
    return pd.DataFrame(data)

# funcion para manejar la subida de archivos (cumple el requisito de no hardcodeo)
@st.cache_data
def load_uploaded_data(uploaded_file):
    # maneja la carga de archivos csv o excel
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    # la primera fila (indice 0) debe ser el deposito con demanda 0
    return df