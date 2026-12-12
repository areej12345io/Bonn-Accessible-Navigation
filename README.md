# ♿ Bonn Accessible Navigation

### GIS-Based Wheelchair Navigation and Road Network Analysis | Bonn, Germany

<p align="center">
  <b>Geospatial Engineering · Location-Based Services · Python · Graph-Based Navigation · Web GIS</b>
</p>

---

## 🌍 About the Project

**Bonn Accessible Navigation** is a GIS-based, location-aware navigation application developed as part of the *Location-Based Services* course at the University of Bonn, Germany.

The project explores how geospatial datasets, digital elevation models, road-network modelling, and graph-based algorithms can support wheelchair-oriented navigation in urban environments.

Using a road-network graph of Bonn together with elevation information and a browser-based interface, the application provides a foundation for exploring routes with accessibility considerations.

The main objective is to connect geospatial data processing with practical navigation functionality and demonstrate how GIS, graph theory, and software engineering can contribute to more inclusive urban mobility.

## 🎯 Project Objectives

- Develop a geospatial navigation application for Bonn.
- Represent urban road infrastructure as a graph.
- Integrate road-network and elevation datasets.
- Explore wheelchair-oriented route planning.
- Process and manage geospatial information using Python.
- Connect backend navigation functionality with a browser-based frontend.
- Apply Location-Based Services concepts to accessible urban mobility.

---

## ✨ Main Project Components

| Component | Description |
|---|---|
| Road Network Modelling | Graph-based representation of the Bonn road network. |
| Geospatial Data Management | Loading and managing road-network and elevation datasets. |
| Navigation Backend | Python modules for graph handling, navigation, and supporting operations. |
| Accessibility-Oriented Navigation | Focus on wheelchair-related route-planning considerations. |
| Web Interface | Browser-based frontend developed using HTML, CSS, and JavaScript. |
| Spatial Data Integration | Use of geographic datasets to support navigation analysis. |

---

## 🏗️ System Architecture

The project follows a modular architecture that separates geospatial data management, navigation logic, and the user interface.

```text
                    USER
                      |
                      v
             WEB-BASED INTERFACE
                HTML / CSS / JS
                      |
                      v
              NAVIGATION BACKEND
                    Python
                      |
             +--------+--------+
             |                 |
             v                 v
        GRAPH HOLDER       NAVIGATION
        Graph Loading      Route Logic
             |                 |
             +--------+--------+
                      |
                      v
              GEOSPATIAL DATA
                      |
             +--------+--------+
             |                 |
             v                 v
        ROAD NETWORK      ELEVATION DATA
          GraphML             DGM1
```

### Backend Modules

**1. `GraphHolder.py`**

Handles graph-related data management, including the road-network graph and graph-loading operations.

**2. `PathRquest.py`**

Defines the structure of path requests using Pydantic's `BaseModel`.

**3. `Navigation.py`**

Contains the navigation service logic and graph-based route-related operations.

**4. `Util.py`**

Provides supporting utility functions used by the navigation and geospatial processing modules, including coordinate transformation functionality.

**5. `main.py`**

Contains the FastAPI application and connects the backend navigation modules with the API interface.

### Frontend

The frontend is organised into the following files:

- `index.html` – Main web interface.
- `styles.css` – Interface styling.
- `scripttest.js` – JavaScript functionality.
- `slider-thumb.svg` – Interface graphic.
- `walking.png` – Walking-related visual asset.

---

## 🧰 Technology Stack

### Programming Languages and Web Technologies

| Technology | Application |
|---|---|
| Python | Backend development, graph processing, and geospatial operations. |
| JavaScript | Frontend interaction and application functionality. |
| HTML5 | Web application structure. |
| CSS3 | User interface styling. |

### Python Libraries

The following libraries are referenced directly in the project source code.

| Library | Application | Source Modules |
|---|---|---|
| [OSMnx](https://osmnx.readthedocs.io/) | Street-network and geospatial graph operations. | `GraphHolder.py`, `Util.py`, `test.py` |
| [NetworkX](https://networkx.org/) | Graph representation and network analysis. | `GraphHolder.py`, `Navigation.py`, `Util.py` |
| [NumPy](https://numpy.org/) | Numerical computation and array operations. | `GraphHolder.py`, `Navigation.py`, `Util.py` |
| [FastAPI](https://fastapi.tiangolo.com/) | Backend API development and HTTP request handling. | `main.py` |
| [Pydantic](https://docs.pydantic.dev/) | Structured data models and path-request validation. | `PathRquest.py` |
| [PyProj](https://pyproj4.github.io/pyproj/stable/) | Coordinate transformations and spatial reference handling. | `Util.py`, `test.py` |
| [Rasterio](https://rasterio.readthedocs.io/) | Raster data access in the test module. | `test.py` |

### Python Standard Library

The project also uses built-in Python modules:

- `os` – File and operating-system operations.
- `pickle` – Serialisation and loading of Python objects.
- `copy` – Object copying operations.

These modules are included with Python and do not require separate installation.

### Geospatial Data and Formats

| Technology / Format | Application |
|---|---|
| GraphML | Road-network graph representation. |
| GeoTIFF | Digital elevation model data. |
| CSV | Dataset metadata. |
| EPSG:25832 | Projected coordinate reference system (ETRS89 / UTM zone 32N). |
| Pickle | Serialisation of the prepared wheelchair graph. |

### Development and Version Control

- Git
- GitHub
- Git Large File Storage (Git LFS)
- Python virtual environments
- Browser-based application interface

### Frontend Technologies

The current frontend uses standard web technologies:

- HTML5
- CSS3
- JavaScript
- SVG graphics

---

## 🗺️ Geospatial Datasets

The application works with geographic information covering Bonn and its surrounding area.

### 1. Road Network – Bonn

**File:** `Bonn.graphml`

The road network is represented in GraphML format, allowing network structure and associated attributes to be stored and processed as a graph.

This dataset forms the basis for graph-based navigation and route analysis.

### 2. Digital Elevation Model – DGM1

The project includes Digital Terrain Model data from North Rhine-Westphalia.

| Dataset | File |
|---|---|
| Bonn elevation data | `dgm_Bonn.tif` |
| Additional elevation tile | `dgm1_05315000_Koeln.tif` |

Elevation information provides terrain data that can support the investigation of topographic conditions relevant to accessible mobility.

**Dataset information:**

- Provider: Land Nordrhein-Westfalen
- Dataset: Digitales Geländemodell 1 (DGM1)
- Format: GeoTIFF
- Spatial reference: EPSG:25832
- Data source: [Open Geodata NRW – DGM1](https://www.opengeodata.nrw.de/produkte/geobasis/dgm/dgm1/)
- Licence: Data Licence Germany – Attribution – Version 2.0 (DL-DE-BY-2.0)

Original metadata and attribution information are available in the `Data` directory.

---

## 📂 Repository Structure

```text
Bonn-Accessible-Navigation/
│
├── Data/
│   ├── Bonn.graphml
│   ├── dgm1_05314000_Bonn_metadata.csv
│   ├── dgm1_05315000_Koeln_metadata.csv
│   └── README.md
│
├── Holder/
│   ├── GraphHolder.py
│   └── PathRquest.py
│
├── Service/
│   ├── Navigation.py
│   └── Util.py
│
├── frontend/
│   ├── index.html
│   └── js/
│       ├── scripttest.js
│       ├── styles.css
│       ├── slider-thumb.svg
│       └── walking.png
│
├── bonn_wheelchair_graph.pkl
├── main.py
├── test.py
├── requirements.txt
├── .gitignore
├── .gitattributes
└── README.md
```

**Note:** The large elevation GeoTIFF files are excluded from the Git repository and remain local. The GraphML road-network file is managed using Git LFS.

---

## 🚀 Installation and Setup

### Prerequisites

- Python 3.x
- Git
- Git LFS
- A modern web browser

### 1. Clone the Repository

```bash
git clone https://github.com/areej12345io/Bonn-Accessible-Navigation.git

cd Bonn-Accessible-Navigation
```

### 2. Download Git LFS Files

The road-network GraphML file is stored using Git Large File Storage.

```bash
git lfs install
git lfs pull
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```cmd
venv\Scripts\activate
```

On Linux or macOS:

```bash
source venv/bin/activate
```

### 4. Install Dependencies

Install the Python packages listed in the requirements file:

```bash
python -m pip install -r requirements.txt
```

### 5. Prepare the Elevation Data

The elevation GeoTIFF files are not included in the repository.

Download the required DGM1 data from [Open Geodata NRW](https://www.opengeodata.nrw.de/produkte/geobasis/dgm/dgm1/) and place the relevant files in the `Data/` directory.

### 6. Run the Application

The main backend file is:

```bash
python main.py
```

Follow the application output for the appropriate frontend access instructions.

---

## 📊 Data Management and Large Files

Some geographic datasets are large and are therefore not included in the standard Git repository.

| File | Storage |
|---|---|
| `Bonn.graphml` | Git LFS |
| `dgm_Bonn.tif` | Excluded from Git |
| `dgm1_05315000_Koeln.tif` | Excluded from Git |
| `bonn_wheelchair_graph.pkl` | Git repository |

The elevation datasets remain local and can be obtained from the official NRW Open Data source.

This approach keeps the repository manageable while preserving the original data-source information.

---

## 🔬 Technical Focus

This project brings together several important areas of geospatial engineering and software development:

- **Graph Theory:** Representing and analysing transportation networks.
- **Location-Based Services:** Using geographic information for navigation applications.
- **Geospatial Data Processing:** Working with road-network and elevation datasets.
- **Urban Accessibility:** Exploring navigation requirements for wheelchair users.
- **Network Analysis:** Using graph-based data structures and operations for route-related analysis.
- **Software Engineering:** Building a modular Python backend and browser-based frontend.
- **Spatial Information Management:** Organising, processing, and integrating geographic datasets.

---

## 🔮 Future Development

Potential improvements include:

- Integration of more detailed sidewalk and pedestrian infrastructure data.
- More comprehensive accessibility attributes for road segments.
- Slope-aware route evaluation using elevation information.
- Comparison of alternative routes based on accessibility criteria.
- Improved interactive map visualisation.
- Real-time location integration.
- Expanded accessibility information for urban mobility.
- Automated testing and improved dependency management.

---

## 👩‍💻 Author

**Areej Fatima**

MSc Geodetic Engineering  
University of Bonn, Germany

**Technical Interests**

Geospatial Engineering · GIS · Remote Sensing · Spatial Data Science · Location-Based Services · Python Development · WebGIS · Intelligent Geospatial Applications

- GitHub: [@areej12345io](https://github.com/areej12345io)
- LinkedIn: [Areej Fatima](https://linkedin.com/in/areej-fatima-98aa4b219)



---

## 🖥️ Application Screenshots

### 1. Bonn Accessible Navigation – Route Planning

The interface displays the shortest route and alternative routes for walking and wheelchair navigation.

![Bonn Accessible Navigation – Route Planning](screenshots/navigation-routes.png)

### 2. Bonn Accessible Navigation – Application Interface

![Bonn Accessible Navigation – Application Interface](screenshots/navigation-interface.png)


















---

