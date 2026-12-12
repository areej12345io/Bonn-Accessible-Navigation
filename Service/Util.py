import osmnx as ox
from pyproj import Transformer
from Holder.GraphHolder import GraphHolder
import math

latlontoxy = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)

# Must match MAX_SLOPE used in GraphHolder when filtering out steep edges
MAX_SLOPE = 0.0833  # 8.33% (ADA standard 1:12)


def findClosestNode(y, x, G, transformer=None):
    """
    Find the graph node id closest to the given (lat, lon).
    
    Parameters:
    - y: latitude
    - x: longitude
    - G: networkx graph
    - transformer: optional transformer to convert coordinates before searching
    
    Returns:
    - node id
    """
    if transformer:
        x, y = transformer.transform(x, y)
    return ox.distance.nearest_nodes(G, x, y)


def findClosestNodeWithDistance(y, x, G, transformer=None):
    """
    Find the closest node and its Euclidean distance (in meters, approximated).
    
    Returns:
    - (node_id, distance_in_meters)
    """
    node = findClosestNode(y, x, G, transformer)
    # Get node coordinates
    node_y = G.nodes[node]['y']
    node_x = G.nodes[node]['x']
    # Approximate distance using haversine formula (simple for small distances)
    lat1, lon1 = y, x
    lat2, lon2 = node_y, node_x
    R = 6371000  # Earth radius in meters
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    dist = R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return node, dist


def get_node_coordinates(G, node_id):
    """
    Return (lat, lon) for a given node.
    """
    return (G.nodes[node_id]['y'], G.nodes[node_id]['x'])


def updateGraphWeights(G, distance_weight, alpha):
    """
    Update the graph weights for each edge to enable wheelchair navigation.

    For every directed edge, the weight is computed as:

        normalized_slope = min(slope / MAX_SLOPE, 1.0)
        weight = length * distance_weight + length * alpha * normalized_slope

    Slope is normalized against MAX_SLOPE (the steepest slope allowed in the
    graph at all, since steeper edges are already removed by GraphHolder).
    This means `alpha` directly controls how many EXTRA multiples of an
    edge's flat distance-cost get added for the steepest allowed edge:

        alpha = 0.0  -> pure distance, slope ignored
        alpha = 1.0  -> a maximally steep edge costs 2x its flat length
        alpha = 2.0  -> a maximally steep edge costs 3x its flat length

    The old formula (slope * alpha * length, unnormalized) made slope's
    contribution negligible (at most ~2% of length even with alpha=0.25),
    since slope values are small fractions (e.g. <= 0.0833). That meant
    Dijkstra effectively always picked the same route as pure shortest-path,
    regardless of alpha. Normalizing fixes that.

    The computed weight is stored in the edge attribute 'weight', which is used
    by Dijkstra's algorithm.

    :param G: networkx graph (MultiDiGraph) that already contains 'length' and 'slope'
              attributes on each edge.
    :param distance_weight: float, weight factor for pure distance (>=0)
    :param alpha: float, penalty factor for uphill slope (>=0)
    """
    for u, v, k, data in G.edges(keys=True, data=True):
        length = data.get('length', 0.0)
        slope = data.get('slope', 0.0)

        # Normalize slope against the max allowed slope, clamp to [0, 1]
        normalized_slope = min(max(slope / MAX_SLOPE, 0.0), 1.0)

        weight = (length * distance_weight) + (length * alpha * normalized_slope)
        data['weight'] = weight


def pathsToCoordinates(G, paths, weight):
    """
    Convert paths to format expected by frontend.

    Walking:
        length = distance
        weight = 0

    Wheelchair:
        length = distance
        weight = weighted cost (distance + slope penalty)
    """

    returnList = []

    for path in paths:

        totalWeight = 0.0
        totalLength = 0.0


        for u, v in zip(path[:-1], path[1:]):

            # Handle parallel edges
            edge_data = G.get_edge_data(u, v)

            if not edge_data:
                continue


            key = list(edge_data.keys())[0]

            edge = edge_data[key]


            # Always calculate physical distance
            totalLength += edge.get(
                "length",
                0.0
            )


            # -----------------------------
            # COST CALCULATION
            # -----------------------------

            if weight == "weight":

                # Wheelchair mode
                totalWeight += edge.get(
                    "weight",
                    edge.get("length", 0.0)
                )

            else:

                # Walking mode
                totalWeight += 0.0



        # Convert coordinates
        pathCoordinates = []

        for node in path:

            x, y = latlontoxy.transform(
                G.nodes[node]['x'],
                G.nodes[node]['y']
            )

            pathCoordinates.append(
                (x, y)
            )


        returnList.append(
            {
                "path": pathCoordinates,
                "length":
                    f"length: {round(totalLength)} m, "
                    f"weight: {round(totalWeight)}"
            }
        )


    return returnList