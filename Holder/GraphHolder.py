import osmnx as ox
import networkx as nx
import numpy as np
import os
import pickle
import rasterio

class GraphHolder:
    _graph = None

    @classmethod
    def get_graph(cls):
        """Return the graph (load from disk if available, otherwise prepare and save)."""
        if cls._graph is None:
            pickle_file = "bonn_wheelchair_graph.pkl"
            if os.path.exists(pickle_file):
                print(f"Loading saved graph from {pickle_file}")
                with open(pickle_file, 'rb') as f:
                    cls._graph = pickle.load(f)
            else:
                print("No saved graph found. Preparing new graph...")
                # Use the correct DEM file that returned valid elevations in test.py
                dem_path = r"C:\Users\Admin\Documents\lectures\LBS\location_based_project\student_code\LBSProject\Data\dgm1_onn.tif"
                cls._graph = cls.__prepareGraph("Bonn, Germany", dem_path)
                with open(pickle_file, 'wb') as f:
                    pickle.dump(cls._graph, f)
                print(f"Graph saved to {pickle_file}")
        return cls._graph

    
    # ==========================================
    # ADD THIS FUNCTION HERE
    # ==========================================

    @classmethod
    def get_wheelchair_graph(cls):
        """
        Return wheelchair accessible graph.

        The loaded graph is already wheelchair prepared:
        - steps removed
        - slopes calculated
        - steep edges removed

        Therefore return the same graph.
        """

        return cls.get_graph()

    @classmethod
    def __prepareGraph(cls, cityName, DEMPath):
        """
        This method is used to prepare the graph and save it.
        """
        print(f"Preparing graph for {cityName} using DEM {DEMPath}")

        # 1. Download graph (simplify=False)
        custom_filter = '["highway"~"footway|path|pedestrian|track|residential"]'
        G = ox.graph_from_place(
            cityName,   # use the parameter, not hardcoded
            network_type="walk",
            custom_filter=custom_filter,
            simplify=False
        )
        print(f"Initial graph (EPSG:4326): {len(G.nodes)} nodes, {len(G.edges)} edges")

        # 1. Download graph (EPSG:4326 lat/lon) with a suitable filter
        place = "Bonn, Germany"
        custom_filter = '["highway"~"footway|path|pedestrian|track|residential"]'
        G = ox.graph_from_place(
            place,
            network_type="walk",
            custom_filter=custom_filter,
            simplify=False
        )
        print(f"Initial graph (EPSG:4326): {len(G.nodes)} nodes, {len(G.edges)} edges")

        # 2. Remove any edges that are 'steps'
        edges_to_remove = []
        for u, v, k, data in G.edges(keys=True, data=True):
            if data.get("highway") == "steps":
                edges_to_remove.append((u, v, k))
        G.remove_edges_from(edges_to_remove)
        print(f"Removed {len(edges_to_remove)} step edges.")

        # 3. Add elevation data from DEM
        # Use the DEM file that worked in test.py (dgm1_05314000_Bonn.tif)
        dem_path = r"C:\Users\Admin\Documents\lectures\LBS\location_based_project\student_code\LBSProject\Data\dgm_Bonn.tif"
        abs_path = os.path.abspath(dem_path)
        print(f"Looking for DEM at: {abs_path}")
        print(f"File exists: {os.path.exists(abs_path)}")

        if os.path.exists(dem_path):
            try:
                # Read DEM CRS dynamically
                with rasterio.open(dem_path) as src:
                    dem_crs = src.crs
                print(f"DEM CRS: {dem_crs}")

                # Project graph to DEM's CRS
                G_proj = ox.project_graph(G, to_crs=dem_crs)
                print(f"Graph projected to {dem_crs}")

                # Add elevations and grades in projected CRS
                G_proj = ox.elevation.add_node_elevations_raster(G_proj, dem_path)
                print("Elevation data added to nodes.")
                G_proj = ox.elevation.add_edge_grades(G_proj, add_absolute=True)
                print("Edge grades (slopes) calculated.")

                # Replace any NaN grade with 0.0 and store slope
                for u, v, k, data in G_proj.edges(keys=True, data=True):
                    grade = data.get("grade_abs", 0.0)
                    if np.isnan(grade):
                        grade = 0.0
                    data["slope"] = grade

                # Debug: print node elevations (optional, for verification)
                nodes_sample = list(G_proj.nodes())[:5]
                for n in nodes_sample:
                    elev = G_proj.nodes[n].get('elevation')
                    print(f"Node {n} elevation: {elev}")

                # Project back to EPSG:4326 (lat/lon) so that nearest node lookup works
                G = ox.project_graph(G_proj, to_crs='EPSG:4326')
                print("Graph reprojected back to EPSG:4326 (lat/lon).")

                # Restore slope attribute after reprojection
                for u, v, k, data in G.edges(keys=True, data=True):
                    grade = data.get("grade_abs", 0.0)
                    if np.isnan(grade):
                        grade = 0.0
                    data["slope"] = grade

                # Debug: print sample slopes
                sample_edges = list(G.edges(keys=True, data=True))[:3]
                print("Sample slopes after reprojection:")
                for u, v, k, d in sample_edges:
                    print(f"  {d.get('slope', 'MISSING')}")

            except Exception as e:
                print(f"Error adding elevation: {e}. Slopes will be set to 0.")
                for u, v, k, data in G.edges(keys=True, data=True):
                    data["slope"] = 0.0
        else:
            print(f"DEM file not found at {dem_path}. Slopes will be set to 0.")
            for u, v, k, data in G.edges(keys=True, data=True):
                data["slope"] = 0.0

        # 4. Enforce feasible inclination constraint (max slope for wheelchair)
        MAX_SLOPE = 0.0833  # 8.33% (ADA standard 1:12)
        steep_edges = []
        for u, v, k, data in G.edges(keys=True, data=True):
            grade = data.get("slope", 0.0)
            if grade > MAX_SLOPE:
                steep_edges.append((u, v, k))
        G.remove_edges_from(steep_edges)
        print(f"Removed {len(steep_edges)} edges steeper than {MAX_SLOPE*100}%.")

        # 5. Remove isolated nodes (nodes with no edges)
        isolated = list(nx.isolates(G))
        G.remove_nodes_from(isolated)
        print(f"Removed {len(isolated)} isolated nodes.")
        print(f"Final graph (EPSG:4326): {len(G.nodes)} nodes, {len(G.edges)} edges")

        return G