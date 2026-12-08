from fastapi.testclient import TestClient
from backend.main import app

client=TestClient(app)

def test_health_and_locations():
    assert client.get("/health").json()["traffic_mode"] == "simulated"
    assert len(client.get("/locations").json()["locations"]) >= 5

def test_route_api_validation_and_response():
    response=client.post("/route/astar",json={"source":"Central Hospital","destination":"Accident Site"})
    assert response.status_code == 200
    assert response.json()["algorithm"] == "A* Search"
    assert response.json()["traffic_summary"]
    assert client.post("/route/dijkstra",json={"source":"bad","destination":"Accident Site"}).status_code == 422

def test_traffic_update_and_recalculate():
    changed=client.post("/traffic/update",json={"edge_id":"road-1","level":"High"})
    assert changed.status_code == 200
    route=client.post("/route/recalculate",json={"source":"Central Hospital","destination":"Accident Site","algorithm":"astar"})
    assert route.status_code == 200
    assert route.json()["nodes"]
