from pydantic import BaseModel

class PathRequest(BaseModel):
    """Request model for navigation endpoints."""
    # Required: coordinates
    lat1: float
    lon1: float
    lat2: float
    lon2: float

    # Navigation mode
    isWheelChair: bool = False
    isShortestPath: bool = True

    # Wheelchair slope weighting (used by shortest & alternative)
    alpha: float = 0.5              # slope penalty factor
    distance_weight: float = 0.0    # base distance multiplier

    # Alternative‑path constraints (Abraham et al.)
    gamma: float = 0.98         # limited sharing threshold (permissive)
    epsilon: float = 0.8          # UBS stretch factor (permissive)
    alpha_alt: float = 0.25          # local optimality threshold (permissive)
    use_speedup: bool = True    # ← ADD THIS LINE
