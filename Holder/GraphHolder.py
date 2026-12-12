import osmnx as ox
import networkx as nx
import numpy as np
import os
import pickle


class GraphHolder:
    _graph = None

    @classmethod
    def get_graph(cls):
        """Load graph from disk or build it once."""
        if cls._graph is None:

            pickle_file = "bonn_wheelchair_graph.pkl"

            if os.path.exists(pickle_file):
                print(f"Loading saved graph from {pickle_file}")
                with open(pickle_file, "rb") as f:
                    cls._graph = pickle.load(f)

            else:
                print("No saved graph found. Preparing new graph...")

                dem_path = r"C:\Users\Admin\Documents\lectures\LBS\location_based_project\student_code\LBSProject\Data\dgm_Bonn.tif"

                cls._graph = cls.__prepare_graph("Bonn, Germany", dem_path)

                with open(pickle_file, "wb") as f:
                    pickle.dump(cls._graph, f)

                print(f"Graph saved to {pickle_file}")

        return cls._graph


    @classmethod
    def __prepare_graph(cls, city_name, dem_path):

        print(f"Preparing graph for {city_name}")
        print(f"Using DEM: {dem_path}")

        # -----------------------------
        # 1. Download graph
        # -----------------------------
        custom_filter = '["highway"~"footway|path|pedestrian|track|residential"]'

        G = ox.graph_from_place(
            city_name,
            network_type="walk",
            custom_filter=custom_filter,
            simplify=False
        )

        print(f"Initial graph: {len(G.nodes)} nodes, {len(G.edges)} edges")

        # -----------------------------
        # 2. Remove stairs ONLY
        # -----------------------------
        G.remove_edges_from([
            (u, v, k)
            for u, v, k, d in G.edges(keys=True, data=True)
            if d.get("highway") == "steps"
        ])

        print("Removed step edges")

        # -----------------------------
        # 3. Elevation + slope
        # -----------------------------
        if os.path.exists(dem_path):

            try:
                G = ox.elevation.add_node_elevations_raster(G, dem_path)
                G = ox.elevation.add_edge_grades(G, add_absolute=True)

                for u, v, k, d in G.edges(keys=True, data=True):
                    slope = d.get("grade_abs", 0.0)

                    if slope is None or (isinstance(slope, float) and np.isnan(slope)):
                        slope = 0.0

                    d["slope"] = float(slope)

                print("Elevation + slope added successfully")

            except Exception as e:
                print(f"[WARN] DEM processing failed: {e}")

                for u, v, k, d in G.edges(keys=True, data=True):
                    d["slope"] = 0.0

        else:
            print("[WARN] DEM missing, slope=0")

            for u, v, k, d in G.edges(keys=True, data=True):
                d["slope"] = 0.0

        # -----------------------------
        # 4. COST FUNCTION (WHEELCHAIR)
        # -----------------------------
        MAX_SLOPE = 0.0833  # 8.33%

        for u, v, k, d in G.edges(keys=True, data=True):

            length = d.get("length", 1.0)
            slope = d.get("slope", 0.0)

            penalty = 1.0 + (8.0 * slope)

            d["weight"] = length * penalty
            d["is_steep"] = slope > MAX_SLOPE

        print("Edge weights computed (slope-based cost model)")

        # -----------------------------
        # 5. Remove isolated nodes
        # -----------------------------
        isolated = list(nx.isolates(G))
        G.remove_nodes_from(isolated)

        print(f"Removed isolated nodes: {len(isolated)}")

        # -----------------------------
        # 6. KEEP ONLY LARGEST COMPONENT
        # -----------------------------
        try:
            G_undirected = G.to_undirected()

            largest_cc = max(nx.connected_components(G_undirected), key=len)
            G = G.subgraph(largest_cc).copy()

            print("Largest connected component extracted")
            print(f"Final graph: {len(G.nodes)} nodes, {len(G.edges)} edges")

        except Exception as e:
            print("[WARN] Connectivity filtering failed:", e)

        # -----------------------------
        # 7. FINAL SAFETY CHECK
        # -----------------------------
        if len(G.edges) == 0:
            raise Exception("Graph is empty after processing!")

        return G