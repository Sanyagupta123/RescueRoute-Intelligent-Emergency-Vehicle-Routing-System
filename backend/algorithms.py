"""Dijkstra and A* route search using simulated travel time as edge cost."""
from heapq import heappush, heappop
from .graph import RoadGraph

def shortest_route(graph: RoadGraph, source: str, destination: str, algorithm="dijkstra"):
    if source not in graph.adjacency:
        raise ValueError(f"Unknown source location: {source}")
    if destination not in graph.adjacency:
        raise ValueError(f"Unknown destination location: {destination}")
    if algorithm not in ("dijkstra", "astar"):
        raise ValueError("Algorithm must be dijkstra or astar")
    frontier = [(0.0, source)]
    costs, previous, explored = {source: 0.0}, {}, 0
    while frontier:
        _, node = heappop(frontier)
        explored += 1
        if node == destination:
            break
        for neighbor, edge in graph.adjacency[node]:
            candidate = costs[node] + graph.edge_time(edge)
            if candidate < costs.get(neighbor, float("inf")):
                costs[neighbor] = candidate
                previous[neighbor] = (node, edge["id"])
                estimate = graph.heuristic_minutes(neighbor, destination) if algorithm == "astar" else 0
                heappush(frontier, (candidate + estimate, neighbor))
    if destination not in costs:
        raise ValueError(f"No route from {source} to {destination}")
    nodes, edge_ids, cursor = [destination], [], destination
    while cursor != source:
        cursor, edge_id = previous[cursor]
        nodes.append(cursor)
        edge_ids.append(edge_id)
    nodes.reverse(); edge_ids.reverse()
    path_edges = [graph.edges[eid] for eid in edge_ids]
    return {
        "algorithm": "Dijkstra" if algorithm == "dijkstra" else "A* Search",
        "nodes": nodes,
        "distance_km": round(sum(e["distance_km"] for e in path_edges), 2),
        "travel_time_min": round(sum(graph.edge_time(e) for e in path_edges), 2),
        "total_cost_min": round(costs[destination], 2),
        "nodes_explored": explored,
        "traffic_summary": {level: sum(e["traffic"] == level for e in path_edges) for level in ("Low", "Medium", "High")},
        "explanation": "Chosen for the lowest traffic-adjusted travel time among reachable routes."
    }
