"""API models shared by the routing service and frontend."""
from typing import Literal
from pydantic import BaseModel, Field

TrafficLevel = Literal["Low", "Medium", "High"]

class RouteRequest(BaseModel):
    source: str
    destination: str

class TrafficUpdate(BaseModel):
    edge_id: str
    level: TrafficLevel

class RecalculateRequest(RouteRequest):
    algorithm: Literal["dijkstra", "astar"] = "astar"

class RouteResult(BaseModel):
    algorithm: str
    nodes: list[str]
    distance_km: float
    travel_time_min: float
    total_cost_min: float
    nodes_explored: int
    traffic_summary: dict[str, int]
    explanation: str
