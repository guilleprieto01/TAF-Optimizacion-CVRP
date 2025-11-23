import pandas as pd
import random

def generar_csv_prueba(filename="pedidos_test.csv", n_puntos=30):
    # Coordenadas base (Centro de Buenos Aires aprox)
    lat_base = -34.6037
    lon_base = -58.3816
    
    data = []
    # 1. El deposito (siempre fila 0)
    data.append(['Deposito', lat_base, lon_base, 0])
    
    # 2. Generar clientes aleatorios alrededor
    for i in range(n_puntos):
        # Variacion aleatoria de +/- 0.03 grados (aprox 3km a la redonda)
        lat = lat_base + random.uniform(-0.03, 0.03)
        lon = lon_base + random.uniform(-0.03, 0.03)
        demanda = random.randint(1, 5) # Pedidos de 1 a 5kg
        nombre = f"Cliente_{i+1}"
        data.append([nombre, lat, lon, demanda])
        
    df = pd.DataFrame(data, columns=['Nombre', 'Lat', 'Lon', 'Demanda'])
    df.to_csv(filename, index=False)
    print(f"Archivo '{filename}' generado con {n_puntos} clientes.")

if __name__ == "__main__":
    generar_csv_prueba()