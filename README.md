# RescueRoute

RescueRoute is an academic emergency vehicle routing demo. It models a small city road network as a weighted graph and compares Dijkstra and A* routes using simulated travel times. It does not consume real traffic feeds or dispatch real vehicles.

## Project overview

Given a start and emergency destination, the app searches the network for a route with the lowest traffic-adjusted travel time. The Leaflet map shows the route, locations, and simulated road conditions. Users can change a road's traffic level and immediately recalculate.

### Objectives and features

- Interactive OpenStreetMap/Leaflet map and location selectors.
- Dijkstra and A* searches over the same graph, with a route-time and distance comparison.
- Low, Medium, and High simulated traffic, with configurable multipliers in `backend/traffic.py`.
- Three sample scenarios, route summary, explored-node count, and traffic breakdown.
- JSON network data, REST API, Pydantic request validation, and pytest coverage.

## Technology and architecture

- Python 3.10+, FastAPI, Pydantic, Uvicorn
- HTML, CSS, JavaScript, Leaflet, and OpenStreetMap tiles
- JSON input graph; Python adjacency lists and a binary heap (`heapq`) for search

`backend/data/road_network.json` contains named junctions with latitude/longitude and undirected roads. Each road has a distance, nominal speed, and traffic level. The graph converts distance/speed into base minutes and applies the traffic multiplier to produce the search cost. The frontend loads nodes and roads from `/locations`, then submits route requests to the API.

## Algorithms

Both algorithms minimize **traffic-adjusted estimated travel time**, not distance. Dijkstra uses a min-priority queue ordered by known cost `g(n)`. A* orders by `g(n) + h(n)`, where `h(n)` is straight-line haversine distance to the destination converted to minutes at 100 km/h.

The heuristic is admissible for this sample: every road's nominal speed is at most 42 km/h and traffic multipliers are at least 1, so straight-line distance divided by 100 km/h cannot exceed the actual road travel cost. This assumes road travel distance is at least straight-line distance and the speed/multiplier model remains unchanged. If future data allow higher speeds or multipliers below 1, update the heuristic bound.

For `V` junctions and `E` road segments, heap-based Dijkstra and A* have worst-case `O((V + E) log V)` time and `O(V + E)` space. A* can explore fewer nodes on useful maps, but performance depends on the heuristic and graph. The reported explored count is the number of nodes removed from the priority queue before the destination is reached.

Distance and time can prefer different roads: a longer road with faster speed or less congestion can have a lower estimated time. The selected route minimizes estimated time; distance is reported for comparison.

## API

Run the API at `http://127.0.0.1:8000`; interactive Swagger docs are at `/docs`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | API status and traffic mode |
| GET | `/locations` | Locations and road segments |
| POST | `/route/dijkstra` | Dijkstra route |
| POST | `/route/astar` | A* route |
| POST | `/traffic/update` | Update a simulated road condition |
| POST | `/route/recalculate` | Recalculate after a traffic update |

Route request body: `{"source":"Central Hospital","destination":"Accident Site"}`. Recalculation also accepts `"algorithm":"astar"`. Traffic update body: `{"edge_id":"road-1","level":"High"}`. Route responses include node sequence, distance in km, estimated minutes, total cost in minutes, explored nodes, traffic counts, and selection explanation. Invalid locations return HTTP 422.

## Install and run

From the project root, create a virtual environment and install dependencies:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Start the backend:

```powershell
uvicorn backend.main:app --reload
```

In a second terminal, serve the static frontend from the project root:

```powershell
py -m http.server 5500 --directory frontend
```

Open `http://127.0.0.1:5500`. The browser needs network access to load Leaflet, Google Fonts, and OpenStreetMap tiles. Keep the API running on port 8000. Traffic changes are in-memory and reset when the backend restarts.

## Tests

Run from the project root:

```powershell
python -m pytest
```

Tests cover route endpoints and validation, A*/Dijkstra optimal-cost agreement, unknown/unreachable nodes, and traffic updates followed by recalculation.

## Screenshots

Capture a screenshot of the running dashboard here after starting the API and frontend. (The repository currently does not include an application screenshot.)

## Limitations and future work

The sample graph is small and illustrative; its coordinates, speeds, roads, and traffic conditions do not represent verified city data. Traffic is simulated and updates are process-local. Map tiles and CDN assets require connectivity. There is no geocoding, live incident feed, turn-by-turn geometry, vehicle dispatch integration, or authentication. A production system would need validated road data, a real traffic provider, privacy/security controls, robust service availability, and emergency-service review. Future academic extensions could add imported road networks, time-dependent traffic, multiple vehicle types, resilient alternatives, and route geometry from a routing provider.

## Viva preparation: 20 questions and answers

1. **Why is a graph used?** Junctions become vertices and road segments become edges, so route search maps directly to paths through the city.
2. **What is an edge weight here?** Estimated travel time after applying a simulated traffic multiplier.
3. **What does Dijkstra do?** It repeatedly expands the reachable junction with the smallest known path cost until it reaches the goal.
4. **What does A* add?** It adds a heuristic estimate of the remaining cost to guide exploration toward the goal.
5. **What is `g(n)`?** The known cost from the start to the current node.
6. **What is `h(n)`?** An estimate of remaining cost; this project uses straight-line distance converted to time.
7. **Why must A*'s heuristic be admissible?** It must not overestimate the true remaining cost if we want to preserve optimality.
8. **Why is this heuristic admissible?** Its assumed 100 km/h is above the graph's maximum nominal speed, and simulated traffic never speeds a road up.
9. **What data structure supports the frontier?** A binary min-heap priority queue.
10. **What is the time complexity?** With a binary heap, worst-case `O((V+E) log V)` for these graph searches.
11. **What is the space complexity?** `O(V+E)` for adjacency data and search bookkeeping.
12. **Are Dijkstra and A* guaranteed to find the same result?** Yes, for nonnegative edge costs and an admissible A* heuristic; costs can tie and produce different paths.
13. **Shortest distance or fastest time?** The optimization weight is estimated travel time; distance is a separate reported metric.
14. **Why can a longer route be selected?** A faster road or lower congestion can outweigh its additional distance in time cost.
15. **How is traffic modeled?** Base travel time is multiplied by 1.0, 1.35, or 1.8 for Low, Medium, or High.
16. **Is traffic real-time?** No. It is an in-memory simulation for demonstration and resets on backend restart.
17. **How does route recalculation work?** An edge's traffic level is updated, then the selected algorithm searches the changed graph again.
18. **What if no path exists?** The search reports a no-route error, which the API returns as HTTP 422.
19. **How can the model be improved?** Use validated road geometry, time-dependent traffic data, and an appropriately bounded heuristic.
20. **Where is this idea useful?** Emergency response planning, logistics, delivery routing, and general navigation, subject to suitable data and operational safeguards.
