import networkx as nx
import numpy as np
from Holder.GraphHolder import GraphHolder
from Service.Util import *
import os
import copy


# -----------------------------
# INTERNAL SHORTEST PATH
# -----------------------------
def _shortest_path(graph, lat1, lon1, lat2, lon2, weight="weight"):
    try:
        source = findClosestNode(lat1, lon1, graph)
        target = findClosestNode(lat2, lon2, graph)

        print(f"\n[DEBUG] Source node: {source}")
        print(f"[DEBUG] Target node: {target}")
        print(f"[DEBUG] Graph nodes: {len(graph.nodes)} edges: {len(graph.edges)}")
        print(f"[DEBUG] Using weight: {weight}")

        # ✅ FIX 1: ensure weight exists (IMPORTANT FOR FRONTEND CONSISTENCY)
        for u, v, k, d in graph.edges(keys=True, data=True):
            if weight not in d:
                d[weight] = d.get("length", 1.0)

        if not nx.has_path(graph, source, target):
            print("[ERROR] No path exists between source and target")
            return []

        path = nx.dijkstra_path(graph, source, target, weight=weight)

        result = pathsToCoordinates(graph, [path], weight)

        if not result:
            print("[WARN] Path computed but conversion failed")

        return result

    except Exception as e:
        print(f"[ERROR] shortest_path failed: {e}")
        return []


# -----------------------------
# ALTERNATIVE PATHS
# -----------------------------
def _alternative_paths(graph, lat1, lon1, lat2, lon2,
                       weight, via_path_cutoff=1.6, max_alternatives=3):

    try:
        source = findClosestNode(lat1, lon1, graph)
        target = findClosestNode(lat2, lon2, graph)

        if not nx.has_path(graph, source, target):
            print("[WARN] No path exists")
            return []

        sp_nodes = nx.dijkstra_path(graph, source, target, weight=weight)
        sp_length = nx.dijkstra_path_length(graph, source, target, weight=weight)

        if sp_length <= 0 or np.isnan(sp_length):
            print("[WARN] Invalid shortest path length")
            return []

        sp_set = set(sp_nodes)
        candidates = []

        nodes_to_try = list(sp_nodes)

        for n in sp_nodes:
            for neighbor in graph.neighbors(n):
                if neighbor not in nodes_to_try:
                    nodes_to_try.append(neighbor)

        nodes_to_try = list(dict.fromkeys(nodes_to_try))

        # ✅ FIX 2: prevent backend overload (important for stability)
        nodes_to_try = nodes_to_try[:1000]

        print(f"[ALT DEBUG] shortest path nodes = {len(sp_nodes)}")
        print(f"[ALT DEBUG] candidate nodes = {len(nodes_to_try)}")

        for node in nodes_to_try:

            if node in (source, target) or node in sp_set:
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
                        for _, d in edge_data.items():
                            total_length += d.get("length", 0.0)
                            break

                stretch = total_length / sp_length

                # KEEP YOUR LOGIC BUT FIX STABILITY
                if stretch > via_path_cutoff * 2.0:
                    continue

                overlap = len(set(full_path) & sp_set)

                if len(sp_set) == 0:
                    continue

                overlap_ratio = overlap / len(sp_set)

                if overlap_ratio > 0.85:
                    continue

                candidates.append((full_path, total_length, stretch, overlap))

            except nx.NetworkXNoPath:
                continue

        print(f"[ALT DEBUG] alternatives found = {len(candidates)}")

        candidates.sort(key=lambda x: (x[2], x[3]))
        best_paths = [c[0] for c in candidates[:max_alternatives]]

        if not best_paths:
            print("[ALT FALLBACK] returning shortest path only")
            return pathsToCoordinates(graph, [sp_nodes], weight)

        return pathsToCoordinates(graph, best_paths, weight)

    except Exception as e:
        print(f"[ERROR] Alternative path failed: {e}")
        return []


# -----------------------------
# WALKING SHORTEST PATH
# -----------------------------
def shortest_path_by_walking(request):
    graph = GraphHolder.get_graph()

    return _shortest_path(
        graph,
        request.lat1,
        request.lon1,
        request.lat2,
        request.lon2,
        weight="weight"
    )


# -----------------------------
# WHEELCHAIR SHORTEST PATH
# -----------------------------
def shortest_path_by_wheelchair(request):
    graph = GraphHolder.get_graph()

    alpha = request.alpha or 0.5
    distance_weight = request.distance_weight or 1.0

    # FIX 3: use copy() instead of deepcopy (performance + stability)
    graph_copy = graph.copy()

    updateGraphWeights(graph_copy, distance_weight, alpha)

    return _shortest_path(
        graph_copy,
        request.lat1,
        request.lon1,
        request.lat2,
        request.lon2,
        weight="weight"
    )


# -----------------------------
# ALTERNATIVE WALKING
# -----------------------------
def alternative_paths_by_walking(request, via_path_cutoff=None):
    via_path_cutoff = getattr(request, "gamma", None) or 1.6
    graph = GraphHolder.get_graph()

    return _alternative_paths(
        graph,
        request.lat1,
        request.lon1,
        request.lat2,
        request.lon2,
        weight="weight",
        via_path_cutoff=via_path_cutoff
    )


# -----------------------------
# ALTERNATIVE WHEELCHAIR
# -----------------------------
def alternative_paths_by_wheelchair(request, via_path_cutoff=None):
    via_path_cutoff = getattr(request, "gamma", None) or 1.6
    graph = GraphHolder.get_graph()

    alpha = request.alpha or 0.5
    distance_weight = request.distance_weight or 1.0

    graph_copy = graph.copy()

    for u, v, k, d in graph_copy.edges(keys=True, data=True):
        base = d.get("length", 1.0)
        slope = d.get("slope", 0.0)

        w = (base * distance_weight) + (slope * alpha * base)

        d["weight"] = 0.0 if np.isnan(w) else w

    return _alternative_paths(
        graph_copy,
        request.lat1,
        request.lon1,
        request.lat2,
        request.lon2,
        weight="weight",
        via_path_cutoff=via_path_cutoff
    )


# -----------------------------
# DEBUG
# -----------------------------
if __name__ == "__main__":
    os.chdir("../")
    GraphHolder.get_graph()