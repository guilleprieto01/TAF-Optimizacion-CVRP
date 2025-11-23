# solver.py

import math
import pandas as pd
from geopy.distance import geodesic
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

# 1. funcion para calcular matriz de distancia geodesica (en metros)
def compute_geodesic_distance_matrix(locations):
    distances = {}
    num_locations = len(locations)
    for from_counter in range(num_locations):
        distances[from_counter] = {}
        for to_counter in range(num_locations):
            if from_counter == to_counter:
                distances[from_counter][to_counter] = 0
            else:
                point_a = locations[from_counter]
                point_b = locations[to_counter]
                distances[from_counter][to_counter] = int(geodesic(point_a, point_b).meters)
    return distances

# 2. funcion principal del solver cvrp
def solve_cvrp(df_data, num_vehicles, vehicle_capacity):
    
    # --- MODIFICACION: Asegurar que las demandas sean enteros ---
    # OR-Tools falla si recibe flotantes (ej: 5.0 en lugar de 5)
    df_data['Demanda'] = df_data['Demanda'].astype(int)
    # ------------------------------------------------------------

    locations = list(zip(df_data['Lat'], df_data['Lon']))
    demands = df_data['Demanda'].tolist()

    manager = pywrapcp.RoutingIndexManager(len(locations), num_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)

    # callback de distancias
    distance_matrix = compute_geodesic_distance_matrix(locations)
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return distance_matrix[from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # restriccion de capacidad
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return demands[from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0, 
        [vehicle_capacity] * num_vehicles, 
        True, 
        'Capacity')

    # parametros de busqueda
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    search_parameters.time_limit.seconds = 5 

    solution = routing.SolveWithParameters(search_parameters)
    
    # Procesamiento del resultado
    if not solution:
        return None, None
        
    routes = []
    total_distance_meters = solution.ObjectiveValue()

    for vehicle_id in range(num_vehicles):
        index = routing.Start(vehicle_id)
        route_nodes = []
        route_distance = 0
        route_load = 0
        
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            route_load += demands[node_index]
            route_nodes.append(df_data.iloc[node_index]['Nombre'])
            
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            
            if not routing.IsEnd(index):
                 route_distance += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
        
        last_node_index = index
        route_distance += routing.GetArcCostForVehicle(previous_index, last_node_index, vehicle_id)
        route_nodes.append(df_data.iloc[manager.IndexToNode(last_node_index)]['Nombre'])

        if route_load > 0:
             routes.append({
                 'vehiculo': vehicle_id + 1,
                 'ruta': route_nodes,
                 'distancia_km': route_distance / 1000, 
                 'carga_total': route_load
             })

    df_routes = pd.DataFrame(routes)
    return df_routes, total_distance_meters / 1000