from pathlib import Path
import heapq
import time
import random
import pandas as pd

REQUIRED_PARCEL_COLUMNS = {"parcel_id", "weight_kg", "deadline", "priority", "value", "location_id"}
REQUIRED_ROAD_COLUMNS = {"from", "to", "distance_km"}

def load_data(data_dir):
    data_dir = Path(data_dir)
    parcels = pd.read_csv(data_dir / "parcels.csv")
    roads = pd.read_csv(data_dir / "roads.csv")
    locations = pd.read_csv(data_dir / "locations.csv")
    if not REQUIRED_PARCEL_COLUMNS.issubset(parcels.columns):
        raise ValueError(f"parcels.csv must contain: {sorted(REQUIRED_PARCEL_COLUMNS)}")
    if not REQUIRED_ROAD_COLUMNS.issubset(roads.columns):
        raise ValueError(f"roads.csv must contain: {sorted(REQUIRED_ROAD_COLUMNS)}")
    if (parcels["weight_kg"] <= 0).any() or (roads["distance_km"] <= 0).any():
        raise ValueError("Parcel weights and road distances must be positive.")
    return parcels, roads, locations

def prioritize_parcels(parcels):
    """Sort by priority (High first), then earliest deadline, then parcel ID."""
    priority_rank = {"High": 0, "Medium": 1, "Low": 2}
    result = parcels.copy()
    result["_priority_rank"] = result["priority"].map(priority_rank).fillna(3)
    result = result.sort_values(
        ["_priority_rank", "deadline", "parcel_id"], kind="mergesort"
    ).drop(columns="_priority_rank")
    return result.reset_index(drop=True)

def knapsack_dp(parcels, capacity):
    """0/1 knapsack: maximize parcel value without exceeding integer kg capacity."""
    rows = parcels.to_dict("records")
    n = len(rows)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i, parcel in enumerate(rows, start=1):
        weight = int(round(float(parcel["weight_kg"])))
        value = int(parcel["value"])
        for cap in range(capacity + 1):
            dp[i][cap] = dp[i - 1][cap]
            if weight <= cap:
                dp[i][cap] = max(dp[i][cap], dp[i - 1][cap - weight] + value)
    selected = []
    cap = capacity
    for i in range(n, 0, -1):
        if dp[i][cap] != dp[i - 1][cap]:
            parcel = rows[i - 1]
            selected.append(parcel)
            cap -= int(round(float(parcel["weight_kg"])))
    selected.reverse()
    total_weight = sum(int(round(float(p["weight_kg"]))) for p in selected)
    return selected, total_weight, dp[n][capacity], dp

def build_graph(roads):
    """Build an undirected weighted adjacency-list graph."""
    graph = {}
    for row in roads.to_dict("records"):
        a, b, distance = str(row["from"]), str(row["to"]), float(row["distance_km"])
        graph.setdefault(a, []).append((b, distance))
        graph.setdefault(b, []).append((a, distance))
    return graph

def dijkstra(graph, start):
    """Return shortest distances and predecessors from start."""
    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}
    if start not in graph:
        raise ValueError(f"Start node '{start}' is not in the road graph.")
    distances[start] = 0.0
    queue = [(0.0, start)]
    while queue:
        current_distance, node = heapq.heappop(queue)
        if current_distance != distances[node]:
            continue
        for neighbor, weight in graph[node]:
            candidate = current_distance + weight
            if candidate < distances.get(neighbor, float("inf")):
                distances[neighbor] = candidate
                previous[neighbor] = node
                heapq.heappush(queue, (candidate, neighbor))
    return distances

def shortest_distance(graph, source, target):
    return dijkstra(graph, source).get(target, float("inf"))

def nearest_neighbor_tour(graph, depot, stops):
    """Nearest-neighbor TSP approximation using Dijkstra road distances."""
    remaining = set(stops)
    route = [depot]
    current = depot
    while remaining:
        choices = [(shortest_distance(graph, current, stop), stop) for stop in remaining]
        distance, next_stop = min(choices)
        if distance == float("inf"):
            raise ValueError(f"No road path from '{current}' to any remaining stop.")
        route.append(next_stop)
        remaining.remove(next_stop)
        current = next_stop
    if len(route) > 1:
        route.append(depot)
    return route

def route_distance(graph, route):
    total = 0.0
    for a, b in zip(route, route[1:]):
        distance = shortest_distance(graph, a, b)
        if distance == float("inf"):
            raise ValueError(f"No route exists between {a} and {b}.")
        total += distance
    return total

def benchmark():
    """Measure algorithm components on deterministic small and larger synthetic inputs."""
    records = []
    for size, label in [(12, "Small"), (120, "Large")]:
        sample = pd.DataFrame({
            "parcel_id": [f"P{i}" for i in range(size)],
            "weight_kg": [random.Random(i).randint(1, 5) for i in range(size)],
            "deadline": [f"{8 + i % 10:02d}:00" for i in range(size)],
            "priority": [["High", "Medium", "Low"][i % 3] for i in range(size)],
            "value": [random.Random(i + 100).randint(10, 100) for i in range(size)],
            "location_id": [f"L{i % 10}" for i in range(size)]
        })
        start = time.perf_counter()
        prioritized = prioritize_parcels(sample)
        records.append({"Algorithm": "Sorting", "Dataset": label, "Items": size,
                        "Runtime (ms)": (time.perf_counter() - start) * 1000})
        start = time.perf_counter()
        knapsack_dp(prioritized, 40 if size == 12 else 200)
        records.append({"Algorithm": "Knapsack DP", "Dataset": label, "Items": size,
                        "Runtime (ms)": (time.perf_counter() - start) * 1000})
        # Connected line graph with extra edges: adequate for comparing graph processing.
        nodes = [f"N{i}" for i in range(max(10, size))]
        road_rows = [{"from": nodes[i], "to": nodes[i+1], "distance_km": 1 + (i % 5)}
                     for i in range(len(nodes)-1)]
        road_rows += [{"from": nodes[i], "to": nodes[i+3], "distance_km": 2.5}
                      for i in range(len(nodes)-3)]
        graph = build_graph(pd.DataFrame(road_rows))
        start = time.perf_counter()
        dijkstra(graph, nodes[0])
        records.append({"Algorithm": "Dijkstra", "Dataset": label, "Items": len(nodes),
                        "Runtime (ms)": (time.perf_counter() - start) * 1000})
        stops = nodes[1:min(8, len(nodes))]
        start = time.perf_counter()
        tour = nearest_neighbor_tour(graph, nodes[0], stops)
        route_distance(graph, tour)
        records.append({"Algorithm": "Nearest Neighbor TSP", "Dataset": label, "Items": len(stops),
                        "Runtime (ms)": (time.perf_counter() - start) * 1000})
    return pd.DataFrame(records)
