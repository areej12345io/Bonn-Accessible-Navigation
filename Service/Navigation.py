import networkx as nx
import numpy as np
import os
import time
import traceback

import copy
from Holder.GraphHolder import GraphHolder
from Service.Util import *

def _bbox_subgraph(graph, lat1, lon1, lat2, lon2, buffer_ratio=0.3, min_buffer=0.003):
    min_lat, max_lat = sorted([lat1, lat2])
    min_lon, max_lon = sorted([lon1, lon2])

    lat_buf = max((max_lat - min_lat) * buffer_ratio, min_buffer)
    lon_buf = max((max_lon - min_lon) * buffer_ratio, min_buffer)

    min_lat, max_lat = min_lat - lat_buf, max_lat + lat_buf
    min_lon, max_lon = min_lon - lon_buf, max_lon + lon_buf

    nodes_in_bbox = [
        n for n, d in graph.nodes(data=True)
        if min_lat <= d.get("y", 0) <= max_lat and min_lon <= d.get("x", 0) <= max_lon
    ]
    return graph.subgraph(nodes_in_bbox).copy()
# -----------------------------
# INTERNAL SHORTEST PATH
# -----------------------------
def _shortest_path(graph, lat1, lon1, lat2, lon2, weight="weight"):
    try:
        source = findClosestNode(lat1, lon1, graph)
        target = findClosestNode(lat2, lon2, graph)

        print(f"[DEBUG] Source = {source}")
        print(f"[DEBUG] Target = {target}")
        print(f"\n[DEBUG] Source node: {source}")
        print(f"[DEBUG] Target node: {target}")
        print(f"[DEBUG] Graph has {len(graph.nodes)} nodes and {len(graph.edges)} edges")

        if source == target:
            node_lat = graph.nodes[source]['y']
            node_lon = graph.nodes[source]['x']
            raise Exception(
                f"Source and target snapped to same node {source} "
                f"at ({node_lat:.4f}, {node_lon:.4f})"
            )

        print(f"[DEBUG] Using weight attribute: {weight}")

        path = nx.dijkstra_path(graph, source, target, weight=weight)
        return pathsToCoordinates(graph, [path], weight)

    except Exception as e:
        raise e


# -----------------------------
# ALTERNATIVE PATHS
# -----------------------------
def _alternative_paths(
    graph, lat1, lon1, lat2, lon2,
    weight,
    opt_path=None,
    opt_length=None,
    alpha=0.25,
    gamma=0.4,
    epsilon=0.8,
    max_alternatives=3,
    use_speedup=True
):
    try:

        search_graph = graph

        if use_speedup:
            candidate_graph = _bbox_subgraph(graph, lat1, lon1, lat2, lon2)
            src_check = findClosestNode(lat1, lon1, candidate_graph)
            tgt_check = findClosestNode(lat2, lon2, candidate_graph)
            if nx.has_path(candidate_graph, src_check, tgt_check):
                search_graph = candidate_graph

        source = findClosestNode(lat1, lon1, search_graph)
        target = findClosestNode(lat2, lon2, search_graph)

        # -------------------------------------------------
        # Calculate optimal path
        # -------------------------------------------------
        
        if opt_path is None:
            opt_path = nx.dijkstra_path(
                search_graph,
                source,
                target,
                weight=weight
            )

        if opt_length is None:
            opt_length = nx.dijkstra_path_length(
                search_graph,
                source,
                target,
                weight=weight
            )

        # Maximum allowed alternative length
        cutoff = (1 + epsilon) * opt_length

        # -------------------------------------------------
        # Dijkstra from source
        # -------------------------------------------------

        dist_s, paths_s = nx.single_source_dijkstra(
            search_graph,
            source,
            cutoff=cutoff,
            weight=weight
        )

        # -------------------------------------------------
        # Dijkstra from target
        # -------------------------------------------------

        reverse_graph = search_graph.reverse(copy=True)

        dist_t, paths_t = nx.single_source_dijkstra(
            reverse_graph,
            target,
            cutoff=cutoff,
            weight=weight
        )

        # -------------------------------------------------
        # Generate candidate via nodes
        # -------------------------------------------------

        candidates = []

        common_nodes = (
            set(dist_s.keys()) &
            set(dist_t.keys())
        )

        for v in common_nodes:

            if v in (source, target):
                continue

            candidate_length = (
                dist_s[v] +
                dist_t[v]
            )

            if candidate_length <= cutoff:
                candidates.append(
                    (
                        candidate_length,
                        v
                    )
                )

        # Randomize similar cost candidates
        np.random.shuffle(candidates)

        # Prefer shorter routes
        candidates.sort(
            key=lambda x: x[0]
        )

        # Keep enough candidates but avoid huge computation
        candidates = candidates[:2000]
# -------------------------------------------------
        # Optimal path edges
        # -------------------------------------------------

        opt_edges = set(
            (
                opt_path[i],
                opt_path[i + 1]
            )
            for i in range(len(opt_path) - 1)
        )

        T = alpha * opt_length

        alternatives = []
        accepted_edge_sets = []
        accepted_via_info = []

        # -------------------------------------------------
        # Evaluate candidate via nodes
        # -------------------------------------------------

        for _, via_node in candidates:

            # Source -> via node
            path_source_via = paths_s[via_node]

            # Via node -> target
            # (reuse the reverse-Dijkstra result instead of recomputing
            # a fresh Dijkstra run for every single candidate)
            if via_node not in paths_t:
                continue

            path_via_target = list(reversed(paths_t[via_node]))

            # Combine both parts
            full_path = (
                path_source_via +
                path_via_target[1:]
            )

            # -------------------------------------------------
            # Calculate route length safely
            # -------------------------------------------------

            path_length = 0.0

            for u, v in zip(
                full_path[:-1],
                full_path[1:]
            ):

                edge_data = search_graph.get_edge_data(u, v)

                if edge_data is None:
                    continue

                key = list(edge_data.keys())[0]

                path_length += edge_data[key].get(
                    weight,
                    edge_data[key].get(
                        "length",
                        0.0
                    )
                )

            # UBS constraint

            if path_length > cutoff:
                continue

            # -------------------------------------------------
            # Constraint: Local optimality (α)
            # -------------------------------------------------

            locally_dominated = False

            for accepted_via, accepted_len in accepted_via_info:

                if (abs(dist_s[via_node] - dist_s[accepted_via]) <= T and
                        abs(dist_t[via_node] - dist_t[accepted_via]) <= T and
                        accepted_len <= path_length):
                    locally_dominated = True
                    break

            if locally_dominated:
                continue

            # -------------------------------------------------
            # Convert path to edges
            # -------------------------------------------------

            alt_edges = set(
                (
                    full_path[i],
                    full_path[i + 1]
                )
                for i in range(len(full_path) - 1)
            )

            # -------------------------------------------------
            # Constraint 1:
            # Limited sharing
            # -------------------------------------------------

            shared_with_optimal = (
                len(alt_edges & opt_edges)
                /
                max(len(opt_edges), 1)
            )

            if shared_with_optimal > gamma:
                continue

            # -------------------------------------------------
            # Constraint 2:
            # Alternatives should differ from each other
            # -------------------------------------------------

            too_similar = False

            for previous_edges in accepted_edge_sets:

                overlap = (
                    len(alt_edges & previous_edges)
                    /
                    max(len(previous_edges), 1)
                )

                if overlap > 0.85:
                    too_similar = True
                    break

            if too_similar:
                continue

            # -------------------------------------------------
            # Accept alternative
            # -------------------------------------------------

            alternatives.append(full_path)
            accepted_edge_sets.append(alt_edges)
            accepted_via_info.append((via_node, path_length))

            if len(alternatives) >= max_alternatives:
                break

        print("Generated alternative paths:", len(alternatives))

        if len(alternatives) == 0:
            alternatives.append(opt_path)

        return pathsToCoordinates(
            graph,
            alternatives,
            weight
        )

    except Exception:
        print("\n========== ALTERNATIVE PATH ERROR ==========")
        traceback.print_exc()
        print("============================================\n")
        raise

# -----------------------------
# WALKING SHORTEST PATH
# -----------------------------
def shortest_path_by_walking(request):

    # Normal pedestrian graph
    graph = GraphHolder.get_graph()

    print("WALKING MODE -> using length")


    # DEBUG: Check edge attributes
    try:
        u, v, k = list(graph.edges(keys=True))[0]

        print("\n===== WALKING GRAPH SAMPLE =====")
        print(graph[u][v][k])
        print("===============================\n")

    except Exception as e:
        print("[DEBUG] Could not print walking edge:", e)


    return _shortest_path(
        graph,
        request.lat1,
        request.lon1,
        request.lat2,
        request.lon2,
        weight="length"      # Distance only (NOT weighted)
    )


# -----------------------------
# WHEELCHAIR SHORTEST PATH
# -----------------------------
def shortest_path_by_wheelchair(request):

    # Wheelchair accessible graph
    graph = GraphHolder.get_wheelchair_graph()

    print("WHEELCHAIR MODE -> creating weighted graph")

    # -----------------------------
    # DEBUG
    # -----------------------------
    print("\n===== WHEELCHAIR GRAPH CHECK =====")
    print("Nodes:", len(graph.nodes))
    print("Edges:", len(graph.edges))

    source = findClosestNode(
        request.lat1,
        request.lon1,
        graph
    )

    target = findClosestNode(
        request.lat2,
        request.lon2,
        graph
    )

    print("Source:", source)
    print("Target:", target)

    print(
        "Path exists before weights:",
        nx.has_path(
            graph,
            source,
            target
        )
    )

    print("===============================\n")
    # -----------------------------


    alpha = getattr(
        request,
        "alpha",
        0.5
    )

    distance_weight = getattr(
        request,
        "distance_weight",
        1.0
    )


    # Default values
    if alpha is None:
        alpha = 0.5


    # Avoid zero distance contribution
    if distance_weight is None or distance_weight <= 0:
        distance_weight = 1.0


    # Copy graph before modifying weights
    graph_copy = copy.deepcopy(graph)


    # Add wheelchair cost function
    from Service.Util import updateGraphWeights

    updateGraphWeights(
        graph_copy,
        distance_weight,
        alpha
    )


    print(
        "Wheelchair weights updated:",
        "distance_weight=",
        distance_weight,
        "alpha=",
        alpha
    )


    # Weighted shortest path
    return _shortest_path(
        graph_copy,
        request.lat1,
        request.lon1,
        request.lat2,
        request.lon2,
        weight="weight"
    )
# =====================================================
# TASK (e)
# Alternative Routes - Abraham et al. (2013)
# =====================================================


# -----------------------------
# WALKING ALTERNATIVES
# -----------------------------
# -----------------------------
# WALKING ALTERNATIVES
# -----------------------------
def alternative_paths_by_walking(request):

    # Full pedestrian network
    graph = GraphHolder.get_graph()


    source = findClosestNode(
        request.lat1,
        request.lon1,
        graph
    )

    target = findClosestNode(
        request.lat2,
        request.lon2,
        graph
    )


    # Optimal walking path (distance only)
    opt_path = nx.dijkstra_path(
        graph,
        source,
        target,
        weight="length"
    )


    opt_length = nx.dijkstra_path_length(
        graph,
        source,
        target,
        weight="length"
    )


    epsilon = getattr(request, "epsilon", 0.5)
    gamma = getattr(request, "gamma", 0.98)
    alpha_alt = getattr(request, "alpha_alt", 0.25)
    use_speedup = getattr(request, "use_speedup", True)


    start_time = time.time()

    result = _alternative_paths(
        graph,

        request.lat1,
        request.lon1,
        request.lat2,
        request.lon2,

        weight="length",     # Walking = distance only

        opt_path=opt_path,
        opt_length=opt_length,

        alpha=alpha_alt,
        gamma=gamma,
        epsilon=epsilon,

        max_alternatives=3,
        use_speedup=use_speedup
    )

    elapsed = time.time() - start_time
    print(f"[TIMING] WALKING alternative_paths took {elapsed:.3f}s (use_speedup={use_speedup})")

    return result


# -----------------------------
# WHEELCHAIR ALTERNATIVES
# -----------------------------
def alternative_paths_by_wheelchair(request):

    # Wheelchair graph
    graph = GraphHolder.get_graph()


    alpha = getattr(request, "alpha", 0.5)

    distance_weight = getattr(
        request,
        "distance_weight",
        1.0
    )


    if distance_weight is None:
        distance_weight = 1.0


    if alpha is None:
        alpha = 0.5


    epsilon = getattr(request, "epsilon", 0.5)
    gamma = getattr(request, "gamma", 0.98)
    alpha_alt = getattr(request, "alpha_alt", 0.25)
    use_speedup = getattr(request, "use_speedup", True)


    # Copy graph before adding wheelchair weights
    graph_copy = copy.deepcopy(graph)


    from Service.Util import updateGraphWeights


    updateGraphWeights(
        graph_copy,
        distance_weight,
        alpha
    )


    source = findClosestNode(
        request.lat1,
        request.lon1,
        graph_copy
    )


    target = findClosestNode(
        request.lat2,
        request.lon2,
        graph_copy
    )


    # Optimal wheelchair path (weighted)
    opt_path = nx.dijkstra_path(
        graph_copy,
        source,
        target,
        weight="weight"
    )


    opt_length = nx.dijkstra_path_length(
        graph_copy,
        source,
        target,
        weight="weight"
    )


    start_time = time.time()

    result = _alternative_paths(
        graph_copy,

        request.lat1,
        request.lon1,
        request.lat2,
        request.lon2,

        weight="weight",     # Wheelchair = slope + distance cost

        opt_path=opt_path,
        opt_length=opt_length,

        alpha=alpha_alt,
        gamma=gamma,
        epsilon=epsilon,

        max_alternatives=3,
        use_speedup=use_speedup
    )

    elapsed = time.time() - start_time
    print(f"[TIMING] WHEELCHAIR alternative_paths took {elapsed:.3f}s (use_speedup={use_speedup})")

    return result
# -----------------------------
# DEBUG RUN
# -----------------------------
if __name__ == "__main__":

    os.chdir("../")

    print("Loading walking graph...")
    GraphHolder.get_walking_graph()

    print("Loading wheelchair graph...")
    GraphHolder.get_wheelchair_graph()