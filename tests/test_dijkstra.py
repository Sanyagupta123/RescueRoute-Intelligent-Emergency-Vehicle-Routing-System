from backend.graph import RoadGraph
from backend.algorithms import shortest_route

def test_dijkstra_returns_connected_fastest_route():
    graph = RoadGraph()
    result = shortest_route(graph, "Central Hospital", "Accident Site", "dijkstra")
    assert result["nodes"][0] == "Central Hospital"
    assert result["nodes"][-1] == "Accident Site"
    assert result["distance_km"] > 0
    assert result["travel_time_min"] > 0

def test_dijkstra_matches_independent_astar_cost():
    graph = RoadGraph()
    dijkstra = shortest_route(graph, "City Fire Station", "Accident Site", "dijkstra")
    astar = shortest_route(graph, "City Fire Station", "Accident Site", "astar")
    assert dijkstra["total_cost_min"] == astar["total_cost_min"]

def test_unreachable_destination_raises():
    graph = RoadGraph({"locations":{"A":{"lat":0,"lon":0},"B":{"lat":0,"lon":0}},"edges":[]})
    try:
        shortest_route(graph,"A","B")
        assert False, "expected no-route error"
    except ValueError as error:
        assert "No route" in str(error)

def test_invalid_location_raises():
    try:
        shortest_route(RoadGraph(),"Unknown","Accident Site")
        assert False, "expected invalid location error"
    except ValueError as error:
        assert "Unknown source" in str(error)
