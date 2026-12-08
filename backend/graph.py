"""Undirected weighted graph loaded from the sample JSON road network."""
import json
from pathlib import Path
from math import radians, sin, cos, asin, sqrt

DATA_FILE = Path(__file__).parent / "data" / "road_network.json"

class RoadGraph:
    def __init__(self, data=None):
        if data is None:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        self.locations = data["locations"]
        self.edges = {edge["id"]: edge for edge in data["edges"]}
        self.adjacency = {name: [] for name in self.locations}
        for edge in self.edges.values():
            self.adjacency[edge["from"]].append((edge["to"], edge))
            self.adjacency[edge["to"]].append((edge["from"], edge))

    def edge_time(self, edge):
        from .traffic import adjusted_time
        base = edge["distance_km"] / edge["speed_kmh"] * 60
        return adjusted_time(base, edge["traffic"])

    def heuristic_minutes(self, node, destination):
        """Straight-line travel time at 100 km/h: a lower bound on road time."""
        a, b = self.locations[node], self.locations[destination]
        lat1, lat2 = radians(a["lat"]), radians(b["lat"])
        dlat, dlon = lat2 - lat1, radians(b["lon"] - a["lon"])
        h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        km = 6371 * 2 * asin(sqrt(h))
        return km / 100 * 60
