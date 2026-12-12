import osmnx as ox
import rasterio
from pyproj import Transformer

# Load your graph (use your existing GraphHolder or just load a small sample)
place = "Bonn, Germany"
G = ox.graph_from_place(place, network_type="walk", simplify=True)

# Get some node coordinates (first 10 nodes)
nodes = list(G.nodes)[:10]
coords = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in nodes]  # (lat, lon)

# Open the DEM
dem_path = "Data/dgm_Bonn.tif"
dem = rasterio.open(dem_path)
print(f"DEM CRS: {dem.crs}")

# Create transformer from WGS84 (EPSG:4326) to DEM CRS
transformer = Transformer.from_crs("EPSG:4326", dem.crs, always_xy=True)

# Sample elevation for each node
for lat, lon in coords:
    # Transform to DEM CRS (x=lon, y=lat)
    x, y = transformer.transform(lon, lat)
    for val in dem.sample([(x, y)]):
        elev = val[0]
        print(f"({lat:.4f}, {lon:.4f}) -> ({x:.1f}, {y:.1f}) elev={elev}")