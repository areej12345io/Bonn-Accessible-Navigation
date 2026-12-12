# ♿ Bonn Accessible Navigation
### GIS-Based Wheelchair Navigation and Road Network Analysis | Bonn, Germany

<p align="center">
  <b>Geospatial Engineering · Location-Based Services · Python · Graph-Based Navigation · Web GIS</b>
</p>

---

## 🌍 About the Project

**Bonn Accessible Navigation** is a GIS-based location-aware navigation application developed as part of the *Location-Based Services* course at the University of Bonn, Germany.

The project explores how geospatial data, digital elevation models, road-network modelling, and graph-based algorithms can support wheelchair-oriented navigation in urban environments.

Using a road-network graph of Bonn together with elevation information and a web-based interface, the application provides a foundation for analysing and exploring routes with accessibility considerations.

The main objective is to connect geospatial data processing with practical navigation functionality and demonstrate how GIS and software engineering can contribute to more inclusive urban mobility.

## 🎯 Project Objectives

- Develop a geospatial navigation application for Bonn.
- Represent urban road infrastructure as a graph.
- Integrate road-network and elevation datasets.
- Explore wheelchair-oriented route planning.
- Process and manage geospatial information using Python.
- Connect backend navigation functionality with a browser-based frontend.
- Demonstrate the application of Location-Based Services to accessible mobility.

---

## ✨ Main Project Components

| Component | Description |
|---|---|
| Road Network Modelling | Graph-based representation of the Bonn road network. |
| Geospatial Data Management | Loading and managing road-network and elevation datasets. |
| Navigation Backend | Python modules for graph handling, navigation and supporting operations. |
| Accessibility-Oriented Navigation | Focus on wheelchair-related route planning considerations. |
| Web Interface | Browser-based frontend developed using HTML, CSS and JavaScript. |
| Spatial Data Integration | Use of geographic datasets to support navigation analysis. |

---

## 🏗️ System Architecture

The project follows a modular architecture that separates the geospatial data, navigation logic, and user interface.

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
        +-------+--------+
        |                |
        v                v
   GRAPH HOLDER      NAVIGATION
   Graph Loading     Route Logic
        |                |
        +-------+--------+
                |
                v
       GEOSPATIAL DATA
                |
        +-------+--------+
        |                |
        v                v
    ROAD NETWORK    ELEVATION DATA
     GraphML           DGM1
```

### Backend Modules

**1. GraphHolder.py**

Responsible for the graph-related data management component, including handling the road-network graph.

**2. PathRquest.py**

Contains path-request-related functionality within the navigation workflow.

**3. Navigation.py**

Implements the navigation service logic and supports route-related operations.

**4. Util.py**

Provides supporting utility functionality used by the backend.

**5. main.py**

The main Python application entry point.

### Frontend

The frontend is organised into:

- `index.html` – Main web interface.
- `styles.css` – Interface styling.
- `scripttest.js` – JavaScript functionality.
- `slider-thumb.svg` – Interface graphic.
- `walking.png` – Walking-related visual asset.

---

## 🧰 Technology Stack

### Programming Languages

| Technology | Application |
|---|---|
| Python | Backend development and geospatial processing |
| JavaScript | Frontend interaction and application functionality |
| HTML5 | Web application structure |
| CSS3 | User interface styling |

### Geospatial Data and Formats

| Technology / Format | Application |
|---|---|
| GraphML | Road-network graph representation |
| GeoTIFF | Digital elevation model data |
| CSV | Dataset metadata |
| EPSG:25832 | Projected coordinate reference system (ETRS89 / UTM zone 32N) |
| Pickle | Serialisation of the prepared wheelchair graph |

### Development and Version Control

- Git
- GitHub
- Git LFS
- Python development environment
- Browser-based application interface

*The exact Python package dependencies and versions should be documented in `requirements.txt` after verification against the source code.*

---

## 🗺️ Geospatial Datasets

The application works with geographic information covering Bonn and its surrounding area.

### 1. Road Network – Bonn

**File:** `Bonn.graphml`

The road network is represented in GraphML format, allowing the network structure and associated attributes to be stored and processed as a graph.

This dataset forms the basis for graph-based navigation and route analysis.

### 2. Digital Elevation Model – DGM1

The project includes Digital Terrain Model data from North Rhine-Westphalia.

| Dataset | File |
|---|---|
| Bonn elevation data | `dgm_Bonn.tif` |
| Additional elevation tile | `dgm1_05315000_Koeln.tif` |

The elevation data provides terrain information that can support the investigation of topographic conditions relevant to accessible mobility.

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
├── .gitignore
├── .gitattributes
└── README.md
```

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

Install the Python packages required by the source code.

```bash
pip install -r requirements.txt
```

*A `requirements.txt` file will be provided after the dependencies are verified.*

### 5. Run the Application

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

This project brings together several important areas of geospatial engineering:

- **Graph Theory:** Representing and analysing transportation networks.
- **Location-Based Services:** Using geographic information for navigation applications.
- **Geospatial Data Processing:** Working with road-network and elevation datasets.
- **Urban Accessibility:** Exploring navigation requirements for wheelchair users.
- **Software Engineering:** Building a modular Python backend and browser-based frontend.
- **Spatial Information Management:** Organising, processing and integrating geographic datasets.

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
- Automated testing and dependency management.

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

## 🎓 Academic Context

Developed as part of the **Location-Based Services (LBS)** project at the University of Bonn, Germany.

The project demonstrates the integration of geospatial datasets, graph-based road-network modelling, and software development for an accessibility-focused navigation application.

---

<p align="center">
  <b>Building geospatial applications for more accessible and intelligent mobility.</b>
</p>
