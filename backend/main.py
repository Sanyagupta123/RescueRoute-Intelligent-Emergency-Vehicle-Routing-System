"""FastAPI application for RescueRoute."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .graph import RoadGraph
from .algorithms import shortest_route
from .models import RouteRequest, TrafficUpdate, RecalculateRequest

app = FastAPI(title="RescueRoute API", version="1.0.0", description="Emergency routing with simulated traffic")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
graph = RoadGraph()

@app.get("/health")
def health():
    return {"status": "ok", "traffic_mode": "simulated"}

@app.get("/locations")
def locations():
    return {"locations": [{"name": name, **coords} for name, coords in graph.locations.items()], "roads": list(graph.edges.values())}

def route(request, algorithm):
    try:
        return shortest_route(graph, request.source, request.destination, algorithm)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.post("/route/dijkstra")
def dijkstra(request: RouteRequest):
    return route(request, "dijkstra")

@app.post("/route/astar")
def astar(request: RouteRequest):
    return route(request, "astar")

@app.post("/traffic/update")
def update_traffic(request: TrafficUpdate):
    if request.edge_id not in graph.edges:
        raise HTTPException(status_code=404, detail="Unknown road segment")
    graph.edges[request.edge_id]["traffic"] = request.level
    return {"edge_id": request.edge_id, "traffic": request.level, "status": "updated"}

@app.post("/route/recalculate")
def recalculate(request: RecalculateRequest):
    return route(request, request.algorithm)
