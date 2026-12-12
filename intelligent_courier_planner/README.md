# Intelligent Courier Planning System

A Python + Streamlit capstone prototype integrating sorting, 0/1 Knapsack Dynamic Programming, Dijkstra shortest paths, Nearest-Neighbor TSP approximation, and runtime benchmarking.

## 1. Requirements
- Python 3.10 or newer
- VS Code
- Internet connection for the first-time package installation

## 2. Open in VS Code
1. Extract `intelligent_courier_planner.zip`.
2. Open the extracted `intelligent_courier_planner` folder in VS Code.
3. Open Terminal → New Terminal.

## 3. Create and activate a virtual environment

Windows PowerShell:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:
```bat
.venv\Scripts\activate.bat
```

## 4. Install dependencies
```bash
python -m pip install -r requirements.txt
```

## 5. Run the application
```bash
streamlit run app.py
```
Open the local URL shown in the terminal (usually http://localhost:8501).

## 6. Input files
- `data/parcels.csv`: parcel ID, weight, deadline, priority, value, delivery location.
- `data/roads.csv`: weighted undirected road edges and distance in km.
- `data/locations.csv`: location IDs and display coordinates.

Keep location IDs consistent between all CSV files.

## 7. Algorithms
1. **Sorting:** stable sorting by priority (High, Medium, Low), then deadline.
2. **0/1 Knapsack DP:** maximizes total parcel value within the vehicle's integer-kg capacity. Parcel weights are rounded to the nearest integer for the DP model.
3. **Dijkstra:** calculates shortest road distances on a weighted graph.
4. **Nearest Neighbor TSP:** repeatedly visits the closest unvisited delivery stop using Dijkstra distances, then returns to the depot. This is an approximation, not a guaranteed globally optimal TSP route.
5. **Benchmarking:** measures sorting, DP, Dijkstra and route-approximation execution times on generated small and larger test inputs. Runtime varies by computer and should be measured during your own run.

## 8. Important modeling assumptions
- Roads are undirected and distances are positive.
- A parcel is delivered at its `location_id`.
- The prototype uses one vehicle and one trip.
- The knapsack objective is maximum `value`; priority sorting is displayed separately and does not force the DP to choose parcels in priority order.
- The route visits each selected delivery location once, even if multiple selected parcels share that location.
- This is an educational prototype; it does not use live maps, traffic, time windows, or multiple vehicles.

## 9. Suggested demonstration
1. Show the input parcel and road CSV tables.
2. Change vehicle capacity and explain how the selected parcel set changes.
3. Expand the DP table and explain the recurrence.
4. Show Dijkstra distances and the approximate route.
5. Run the benchmark and show the generated chart and CSV under `outputs/`.

## 10. Project structure
```text
intelligent_courier_planner/
├── app.py
├── courier.py
├── requirements.txt
├── README.md
├── data/
│   ├── parcels.csv
│   ├── roads.csv
│   └── locations.csv
└── outputs/
```
