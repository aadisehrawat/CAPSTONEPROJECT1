import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from courier import load_data, prioritize_parcels, knapsack_dp, build_graph, dijkstra, nearest_neighbor_tour, route_distance, benchmark

st.set_page_config(page_title="Intelligent Courier Planner", page_icon="📦", layout="wide")
st.title("📦 Intelligent Courier Planning System")
st.caption("Parcel prioritization • Dynamic programming • Shortest paths • TSP approximation • Runtime analysis")

ROOT = Path(__file__).parent
DATA = ROOT / "data"

with st.sidebar:
    st.header("Trip settings")
    capacity = st.number_input("Vehicle capacity (kg)", min_value=1, value=7, step=1)
    depot = st.text_input("Depot location ID", value="DEPOT")
    st.info("Edit the CSV files in the data folder to use your own parcels and road network.")

try:
    parcels, roads, locations = load_data(DATA)
    if depot not in set(locations["location_id"]):
        st.error(f"Depot '{depot}' is not present in locations.csv.")
        st.stop()
except Exception as exc:
    st.error(f"Could not load input data: {exc}")
    st.stop()

st.subheader("1. Input data")
c1, c2, c3 = st.columns(3)
c1.metric("Parcels", len(parcels))
c2.metric("Delivery locations", len(locations) - 1)
c3.metric("Vehicle capacity", f"{capacity} kg")
with st.expander("View parcel dataset"):
    st.dataframe(parcels, use_container_width=True)
with st.expander("View road connections"):
    st.dataframe(roads, use_container_width=True)

st.subheader("2. Prioritize parcels")
sorted_parcels = prioritize_parcels(parcels)
st.dataframe(sorted_parcels, use_container_width=True)

st.subheader("3. Optimize the packing plan")
selected, total_weight, total_value, dp_table = knapsack_dp(sorted_parcels, int(capacity))
left, right = st.columns(2)
left.metric("Selected parcels", len(selected))
right.metric("Packed weight", f"{total_weight} / {capacity} kg")
st.write("**Selected parcels**")
if selected:
    st.dataframe(pd.DataFrame(selected), use_container_width=True)
else:
    st.warning("No parcel fits the selected capacity.")
st.caption(f"Total priority value packed: {total_value}")
with st.expander("Show dynamic programming table"):
    st.dataframe(pd.DataFrame(dp_table), use_container_width=True)

st.subheader("4. Generate delivery route")
graph = build_graph(roads)
delivery_ids = list(dict.fromkeys(p["location_id"] for p in selected))
unknown = [x for x in delivery_ids if x not in graph]
if unknown:
    st.error(f"Selected parcel locations missing from roads.csv: {unknown}")
else:
    # Dijkstra shortest paths from the depot to every selected delivery point.
    shortest = {depot: dijkstra(graph, depot)}
    for node in delivery_ids:
        if node not in shortest:
            shortest[node] = dijkstra(graph, node)
    if delivery_ids:
        tour = nearest_neighbor_tour(graph, depot, delivery_ids)
        total_km = route_distance(graph, tour)
        st.success("Route generated")
        st.write(" → ".join(tour))
        st.metric("Approximate route distance", f"{total_km:.2f} km")
        with st.expander("Dijkstra shortest-path distances from depot"):
            rows = []
            for node in delivery_ids:
                rows.append({"Destination": node, "Shortest distance (km)": shortest[depot].get(node, float("inf"))})
            st.dataframe(pd.DataFrame(rows), use_container_width=True)
    else:
        st.info("No parcels were selected, so there are no delivery stops.")

st.subheader("5. Runtime performance")
if st.button("Run benchmark (small and larger inputs)", type="primary"):
    result = benchmark()
    st.dataframe(result, use_container_width=True)
    fig, ax = plt.subplots()
    x = range(len(result))
    ax.bar([f"{a}\n{b}" for a, b in zip(result["Algorithm"], result["Dataset"])], result["Runtime (ms)"])
    ax.set_ylabel("Runtime (milliseconds)")
    ax.set_title("Algorithm runtime comparison")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    st.pyplot(fig)
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    result.to_csv(out / "runtime_results.csv", index=False)
    fig.savefig(out / "runtime_chart.png", dpi=160)
    st.caption("Benchmark results are saved in the outputs folder.")

st.subheader("6. Export")
if selected:
    st.download_button("Download selected parcels CSV",
        pd.DataFrame(selected).to_csv(index=False).encode("utf-8"),
        file_name="selected_parcels.csv", mime="text/csv")
