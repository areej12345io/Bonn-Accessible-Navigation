from pydantic import BaseModel
class PathRequest(BaseModel):
    lat1: float
    lon1: float
    lat2: float
    lon2: float
    isWheelChair: bool
    isShortestPath: bool
    distance_weight: float
    epsilon: float = 0.25
    gamma: float | None = None
    alpha: float = 0.25
