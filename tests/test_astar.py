from backend.graph import RoadGraph
from backend.algorithms import shortest_route

def test_astar_is_optimal_and_reports_algorithm():
    graph=RoadGraph()
    a=shortest_route(graph,"North Clinic","Riverside Junction","astar")
    d=shortest_route(graph,"North Clinic","Riverside Junction","dijkstra")
    assert a["total_cost_min"] == d["total_cost_min"]
    assert a["algorithm"] == "A* Search"
