"""Traffic multipliers used by the simulation (not live traffic data)."""
TRAFFIC_MULTIPLIERS = {"Low": 1.0, "Medium": 1.35, "High": 1.8}

def adjusted_time(base_minutes: float, level: str) -> float:
    return base_minutes * TRAFFIC_MULTIPLIERS[level]
