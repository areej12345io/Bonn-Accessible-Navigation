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


app = FastAPI()



# -----------------------------
# INIT GRAPH
# -----------------------------

# Base graph
# Walking and wheelchair handling
# are done inside Navigation.py

g = GraphHolder.get_graph()



# -----------------------------
# ROOT
# -----------------------------

@app.get("/")
def root():

    return {
        "message": "LBS Navigation API is running",
        "graph_nodes": len(g.nodes),
        "graph_edges": len(g.edges)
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

    print("\n==============================")
    print("REQUEST RECEIVED")
    print(request)
    print("==============================\n")


    try:

        if request.isShortestPath:

            print("MODE: SHORTEST PATH")

            return await process_shortest_path(request)


        else:

            print("MODE: ALTERNATIVE PATH")

            return await process_alternative_path(request)



    except Exception as e:

        print("\n******** MAIN ERROR ********")
        print(type(e))
        print(e)
        print("****************************\n")


        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



# -----------------------------
# SHORTEST PATH
# -----------------------------

async def process_shortest_path(request: PathRequest):

    print("\n========== PROCESS SHORTEST PATH ==========")

    print(
        "Wheelchair:",
        request.isWheelChair
    )


    try:


        if request.isWheelChair:

            print(
                "Calling shortest_path_by_wheelchair()"
            )


            result = shortest_path_by_wheelchair(
                request
            )


        else:

            print(
                "Calling shortest_path_by_walking()"
            )


            result = shortest_path_by_walking(
                request
            )



        print(
            "Shortest path completed successfully"
        )


        return {
            "paths": result
        }



    except Exception as e:


        print("\n******** SHORTEST PATH ERROR ********")
        print(type(e))
        print(e)
        print("**************************************\n")



        if "No path" in str(e):

            return {
                "paths": []
            }



        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



# -----------------------------
# ALTERNATIVE PATH
# -----------------------------

async def process_alternative_path(request: PathRequest):


    print("\n========== PROCESS ALTERNATIVE PATH ==========")


    print(
        "Wheelchair:",
        request.isWheelChair
    )


    try:


        if request.isWheelChair:


            print(
                "Calling alternative_paths_by_wheelchair()"
            )


            result = alternative_paths_by_wheelchair(
                request
            )



        else:


            print(
                "Calling alternative_paths_by_walking()"
            )


            result = alternative_paths_by_walking(
                request
            )



        print(
            "Alternative path completed successfully"
        )



        return {
            "paths": result
        }



    except Exception as e:



        print("\n******** ALTERNATIVE PATH ERROR ********")
        print(type(e))
        print(e)
        print("*****************************************\n")



        if "No path" in str(e):

            return {
                "paths": []
            }



        raise HTTPException(
            status_code=500,
            detail=str(e)
        )