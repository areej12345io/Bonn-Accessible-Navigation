from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from Holder.GraphHolder import GraphHolder
from Holder.PathRquest import PathRequest
from Service.Navigation import (
    shortest_path_by_wheelchair,
    shortest_path_by_walking,
    alternative_paths_by_walking,
    alternative_paths_by_wheelchair
)
from Holder.GraphHolder import GraphHolder
          # force rebuild
app = FastAPI()

# -----------------------------
# INIT GRAPH
# -----------------------------
g = GraphHolder.get_graph()

@app.get("/")
def root():
    return {
        "message": "LBS Navigation API is running",
        "graph_nodes": len(g.nodes)
    }

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# MAIN ROUTE
# -----------------------------
@app.post("/get-path/")
async def get_path(request: PathRequest):

    print(f"Request received: {request}")

    try:
        # DO NOT overwrite user parameters anymore
        # Step 2 parameters are now USER CONTROLLED

        if request.isShortestPath:
            return await process_shortest_path(request)
        else:
            return await process_alternative_path(request)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# SHORTEST PATH
# -----------------------------
async def process_shortest_path(request: PathRequest):
    try:
        if request.isWheelChair:
            return shortest_path_by_wheelchair(request)
        else:
            return shortest_path_by_walking(request)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# ALTERNATIVE PATH
# -----------------------------
async def process_alternative_path(request: PathRequest):
    try:
        if request.isWheelChair:
            return alternative_paths_by_wheelchair(request)
        else:
            return alternative_paths_by_walking(request)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))