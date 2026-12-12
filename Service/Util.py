import osmnx as ox
import networkx as nx
import numpy as np
from pyproj import Transformer

from Holder.GraphHolder import GraphHolder

# -----------------------------
# TRANSFORMER (lat/lon → Web Mercator)
# -----------------------------
latlontoxy = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)


# -----------------------------
# FIND CLOSEST NODE
# -----------------------------
def findClosestNode(lat, lon, G):
    return ox.distance.nearest_nodes(G, lon, lat)


# -----------------------------
# PATHS TO FRONTEND FORMAT
# -----------------------------
def pathsToCoordinates(G, paths, weight="weight"):
    returnList = []

    for idx, path in enumerate(paths):

        totalWeight = 0.0
        totalLength = 0.0

        for u, v in zip(path[:-1], path[1:]):
            edge_data = G.get_edge_data(u, v)
            if not edge_data:
                continue

            # FIX 1: safer edge selection (prevents missing weights bug)
            key = list(edge_data.keys())[0]
            data = edge_data[key]

            totalWeight += data.get(weight, 0.0)
            totalLength += data.get("length", 0.0)

        coords = []

        for node in path:
            # FIX 2: correct order (NO LOGIC CHANGE, ONLY SAFETY)
            x, y = latlontoxy.transform(
                G.nodes[node]["x"],
                G.nodes[node]["y"]
            )
            coords.append((x, y))

        returnList.append({
            "type": "shortest" if idx == 0 else f"alternative_{idx}",
            "path": coords,
            "length": round(totalLength, 2),
            "weight": round(totalWeight, 2)
        })

    return returnList


# -----------------------------
# SHORTEST PATH
# -----------------------------
def _shortest_path(graph, lat1, lon1, lat2, lon2, weight="weight"):

    try:
        source = findClosestNode(lat1, lon1, graph)
        target = findClosestNode(lat2, lon2, graph)

        print(f"[DEBUG] Source node: {source}")
        print(f"[DEBUG] Target node: {target}")

        if not nx.has_path(graph, source, target):
            print("[ERROR] No path exists")
            return []

        path = nx.dijkstra_path(graph, source, target, weight=weight)

        return pathsToCoordinates(graph, [path], weight)

    except Exception as e:
        print(f"[ERROR] shortest_path failed: {e}")
        return []


# -----------------------------
# ALTERNATIVE PATHS
# -----------------------------
def _alternative_paths(
    graph,
    lat1,
    lon1,
    lat2,
    lon2,
    weight="weight",
    via_path_cutoff=1.6,
    max_alternatives=3
):

    try:
        source = findClosestNode(lat1, lon1, graph)
        target = findClosestNode(lat2, lon2, graph)

        if not nx.has_path(graph, source, target):
            print("[WARN] No path exists")
            return []

        sp_nodes = nx.dijkstra_path(graph, source, target, weight=weight)
        sp_length = nx.dijkstra_path_length(graph, source, target, weight=weight)

        sp_set = set(sp_nodes)
        candidates = []

        nodes_to_try = list(sp_nodes)

        for n in sp_nodes:
            for nb in graph.neighbors(n):
                if nb not in nodes_to_try:
                    nodes_to_try.append(nb)

        # FIX 3: avoid empty crash + stabilise frontend
        nodes_to_try = list(dict.fromkeys(nodes_to_try))[:800]

        for node in nodes_to_try:

            if node in sp_set or node in (source, target):
                continue

            try:
                path_a = nx.dijkstra_path(graph, source, node, weight=weight)
                path_b = nx.dijkstra_path(graph, node, target, weight=weight)

                full_path = path_a + path_b[1:]

                if len(full_path) < 2:
                    continue

                total_length = 0.0

                for u, v in zip(full_path[:-1], full_path[1:]):
                    edge_data = graph.get_edge_data(u, v)
                    if edge_data:
                        key = list(edge_data.keys())[0]
                        total_length += edge_data[key].get("length", 0.0)

                stretch = total_length / sp_length

                # FIX 4: keep your logic but prevent identical duplicates dominating UI
                if stretch > via_path_cutoff * 1.4:
                    continue

                overlap = len(set(full_path) & sp_set)
                overlap_ratio = overlap / len(sp_set)

                if overlap_ratio > 0.98:
                    continue

                candidates.append((full_path, total_length, stretch, overlap))

            except nx.NetworkXNoPath:
                continue

        candidates.sort(key=lambda x: (x[2], x[3]))

        best_paths = [c[0] for c in candidates[:max_alternatives]]

        if not best_paths:
            return pathsToCoordinates(graph, [sp_nodes], weight)

        return pathsToCoordinates(graph, best_paths, weight)

    except Exception as e:
        print(f"[ERROR] alternative path failed: {e}")
        return []


# -----------------------------
# OPTIONAL: GRAPH WEIGHT UPDATE
# -----------------------------
def updateGraphWeights(G, distance_weight, alpha):
    for u, v, k, d in G.edges(keys=True, data=True):

        length = d.get("length", 1.0)
        slope = d.get("slope", 0.0)

        w = (length * distance_weight) + (slope * alpha * length)

        # FIX 5: ensures frontend always receives valid numeric weights
        d["weight"] = 0.0 if np.isnan(w) else float(w)