/**** old line array to clear layers ***/
const oldLineArr = [];

const addLayer = (layer, addToOldLineArr = true) => {
    MAP.addLayer(layer);
    if (addToOldLineArr) {
        oldLineArr.push(layer);
    }
    MAP.render();
};

const clearLayer = (layer) => {
    MAP.removeLayer(layer);
};

const createLayerVector = (features) => {
    return new ol.layer.Vector({
        source: new ol.source.Vector({
            features: features
        })
    });
};

const clearOldLayers = () => {
    if (oldLineArr.length > 0) {
        oldLineArr.forEach(item => clearLayer(item));
        oldLineArr.splice(0, oldLineArr.length);
    }
};
/************* --------------------- *************/

/**** CONSTANTS ******/
const BASE_URL = "http://127.0.0.1:8000";
const LEFT_BOTTOM = ol.proj.transform([7.004813999686911, 50.67771640948173], "EPSG:4326", "EPSG:3857");
const RIGHT_TOP = ol.proj.transform([7.19776199427912, 50.768218129933224], "EPSG:4326", "EPSG:3857");
/**** -------- *****/

/**** MIN_MAX_COORDS *****/
const MIN_X = LEFT_BOTTOM[0];
const MIN_Y = LEFT_BOTTOM[1];
const MAX_X = RIGHT_TOP[0];
const MAX_Y = RIGHT_TOP[1];
/**** -------- *****/

/****** MARKER ICONS ******/
const FIRST_MARKER_ICON = new ol.style.Style({
    image: new ol.style.Icon({
        crossOrigin: 'anonymous',
        src: 'https://cdn1.iconfinder.com/data/icons/web-55/32/web_1-1024.png',
        scale: "0.03"
    }),
});

const SECOND_MARKER_ICON = new ol.style.Style({
    image: new ol.style.Icon({
        crossOrigin: 'anonymous',
        src: 'https://cdn4.iconfinder.com/data/icons/twitter-29/512/157_Twitter_Location_Map-1024.png',
        scale: "0.04"
    }),
});
/**** -------- *****/

/****** MARKERS ******/
const FIRST_MARKER = new ol.Feature({ geometry: new ol.geom.Point(1,1) });
FIRST_MARKER.setStyle(FIRST_MARKER_ICON);

const SECOND_MARKER = new ol.Feature({ geometry: new ol.geom.Point(1,1) });
SECOND_MARKER.setStyle(SECOND_MARKER_ICON);
/**** -------- *****/

/***** INPUT ELEMENTS *****/
const firstCoordInput = document.getElementById("coord1");
const secondCoordInput = document.getElementById("coord2");
/**** -------- *****/

/****** LAYERS ******/
const TILE_LAYER = new ol.layer.Tile({ source: new ol.source.OSM() });
/**** -------- *****/

/**** MAP ****/
const MAP = new ol.Map({
    target: 'map',
    layers: [ TILE_LAYER ],
    view: new ol.View({
        center: ol.proj.fromLonLat([(MIN_X + MAX_X)/2, (MAX_Y + MIN_Y)/2]),
        zoom: 14,
        maxZoom: 20,
        minZoom: 12,
        extent: [MIN_X, MIN_Y, MAX_X, MAX_Y],
    })
});
/**** -------- *****/
/***** PRESET STYLES – DASHED / DOTTED LINES *****/

const SHORTEST_PATH_STYLE = new ol.style.Style({
    stroke: new ol.style.Stroke({
        color: '#0080ff',
        width: 5,
        lineDash: [0, 0]   // solid line (or remove this line)
    })
});

const ALTERNATIVE1_PATH_STYLE = new ol.style.Style({
    stroke: new ol.style.Stroke({
        color: '#ff0000',
        width: 4,
        lineDash: [10, 6]   // dashed line
    })
});

const ALTERNATIVE2_PATH_STYLE = new ol.style.Style({
    stroke: new ol.style.Stroke({
        color: '#bf00ff',
        width: 4,
        lineDash: [2, 6]    // dotted line effect
    })
});

const STYLES = [
    SHORTEST_PATH_STYLE,
    ALTERNATIVE1_PATH_STYLE,
    ALTERNATIVE2_PATH_STYLE
];/**** -------- *****/

/***** VARIABLES *****/
let counter = 0;
let firstMarkerLayer;
let secondMarkerLayer;
/**** -------- *****/

/**
 * Compute length (in meters) from an array of projected (EPSG:3857) coordinates.
 */
function computePathLength(coords) {
    if (!coords || coords.length < 2) return 0;
    let total = 0;
    for (let i = 0; i < coords.length - 1; i++) {
        const p1 = coords[i];
        const p2 = coords[i + 1];
        if (!Array.isArray(p1) || p1.length < 2 || !Array.isArray(p2) || p2.length < 2) continue;
        const dx = p1[0] - p2[0];
        const dy = p1[1] - p2[1];
        total += Math.sqrt(dx*dx + dy*dy);
    }
    return total;
}

/**
 * Extract weight from the length string (e.g., "length: 2157 m, weight: 2157")
 */
function extractWeight(lengthStr) {
    if (!lengthStr || typeof lengthStr !== 'string') return '';
    const match = lengthStr.match(/weight:\s*(\d+)/);
    if (match) {
        return `, weight: ${match[1]}`;
    }
    return '';
}

/**
 * drawPaths – expects an array of path objects from the backend.
 * Each object has a "path" array of [x, y] in EPSG:3857.
 */
function drawPaths(paths) {
    console.log("🔍 drawPaths called with:", paths);
    clearOldLayers();

    if (!paths || !Array.isArray(paths) || paths.length === 0) {
        console.warn("No paths to draw.");
        return;
    }

    // Extract coordinate arrays from each path object
    const allPaths = [];
    for (let i = 0; i < paths.length; i++) {
        const item = paths[i];
        let coords = null;
        if (item && typeof item === 'object' && item.path && Array.isArray(item.path)) {
            coords = item.path;
        } else if (Array.isArray(item)) {
            // If it's already an array of coordinates, use it directly
            coords = item;
        }
        if (coords && coords.length >= 2) {
            allPaths.push(coords);
            console.log(`✅ Path ${i} extracted (first 2 points):`, coords.slice(0, 2));
        } else {
            console.warn(`Path ${i} could not be parsed.`);
        }
    }

    if (allPaths.length === 0) {
        console.warn("No valid coordinate paths.");
        return;
    }

    // Clear legend
    const legendList = document.getElementById('legend-list');
    legendList.innerHTML = '';

    // Collect all points for auto-zoom
    let allCoords = [];

    for (let i = 0; i < allPaths.length; i++) {
        const coords = allPaths[i];
        if (!coords || coords.length < 2) continue;

        // coords are already in EPSG:3857 – use directly
        const lineString = new ol.geom.LineString(coords);
        const lineFeature = new ol.Feature({ geometry: lineString });

        const styleIdx = i % STYLES.length;
        lineFeature.setStyle(STYLES[styleIdx]);
        const layer = createLayerVector([lineFeature]);
        addLayer(layer);

        // Collect for zoom
        allCoords = allCoords.concat(coords);

        // Compute length in meters
        const lengthM = computePathLength(coords);
        const lengthKm = isNaN(lengthM) ? '?' : (lengthM / 1000).toFixed(2);

        // Extract weight from the original item
        const item = paths[i];
        const weightDisplay = item && item.length ? extractWeight(item.length) : '';

        // Legend entry
        const legendItem = document.createElement('li');
        legendItem.className = 'legend-item';
        const label = i === 0 ? 'Shortest Path' : `Alternative ${i}`;
        const color = STYLES[styleIdx].getStroke().getColor();
        legendItem.innerHTML = `
            <span style="width: 20px; height: 4px; background-color: ${color}; display: inline-block; margin-right: 5px;"></span>
            ${label} – ${lengthKm} km${weightDisplay}`;
        legendList.appendChild(legendItem);
    }

    // Auto-zoom to the path extent
    if (allCoords.length > 0) {
        const extent = ol.extent.boundingExtent(allCoords);
        MAP.getView().fit(extent, { padding: [50, 50, 50, 50], maxZoom: 17 });
        console.log("✅ Zoomed to path extent:", extent);
    }
}

/**** EVENT LISTENERS ****/
MAP.on("click", function (e) {
    clearOldLayers();
    const position = ol.proj.toLonLat(e.coordinate);
    if (counter % 2 === 0) {
        if (secondMarkerLayer) clearLayer(secondMarkerLayer);
        FIRST_MARKER.getGeometry().setCoordinates(e.coordinate);
        firstMarkerLayer = createLayerVector([FIRST_MARKER]);
        addLayer(firstMarkerLayer, false);
        firstCoordInput.value = position[0].toFixed(7) + "," + position[1].toFixed(7);
        counter++;
    } else {
        SECOND_MARKER.getGeometry().setCoordinates(e.coordinate);
        secondMarkerLayer = createLayerVector([SECOND_MARKER]);
        addLayer(secondMarkerLayer, false);
        secondCoordInput.value = position[0].toFixed(7) + "," + position[1].toFixed(7);
        counter++;
    }
});

/**** METHODS ******/
const toggleLoadingState = (isLoading) => {
    const findPathBtn = document.getElementById("findPathBtn");
    const loadingIndicator = document.getElementById("loadingIndicator");
    if (isLoading) {
        findPathBtn.disabled = true;
        findPathBtn.style.opacity = "0.6";
        loadingIndicator.style.display = "inline-block";
    } else {
        findPathBtn.disabled = false;
        findPathBtn.style.opacity = "1";
        loadingIndicator.style.display = "none";
    }
};

async function findPath() {
    clearOldLayers();
    const [lon1, lat1] = firstCoordInput.value.split(",").map(parseFloat);
    const [lon2, lat2] = secondCoordInput.value.split(",").map(parseFloat);
    if (isNaN(lat1) || isNaN(lon1) || isNaN(lat2) || isNaN(lon2)) {
        alert("Please select two points on the map first.");
        return;
    }

    // Fixed alpha for slope weight (you can change this if you add a dedicated slider)
    const requestBody = {
        lat1, lon1, lat2, lon2,
        isWheelChair: document.getElementById('isWheelChair').checked,
        isShortestPath: !document.getElementById('isAlternatePathBtn').checked,
        // distance_weight stays fixed at 1.0 – it's the baseline unit, no slider needed
        distance_weight: 1.0,
        epsilon: parseFloat(document.getElementById("lengthRestrictionRange").value) / 100,
        gamma: parseFloat(document.getElementById("sharedLengthRestrictionRange").value) / 100,
        // alpha (slope penalty) – now actually driven by the "Slope Weight" slider,
        // scaled 0–5 instead of 0–1 so it's strong enough to compete with distance_weight
        alpha: (parseFloat(document.getElementById("slopeRange").value) / 100) * 5,
        // alpha_alt (local optimality for alternative-route diversity) – unrelated to slope
        alpha_alt: parseFloat(document.getElementById("localOptimalityRange").value) / 100
    };

    

    const url = `${BASE_URL}/get-path/`;
    console.log("Sending request to:", url, "with body:", requestBody);
    toggleLoadingState(true);

    try {
        const response = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(requestBody)
        });
        const data = await response.json();
        console.log("Response data:", data);
        if (data && data.paths) {
            drawPaths(data.paths);
        } else {
            console.warn("No paths field in response:", data);
            clearOldLayers();
        }
    } catch (error) {
        console.error("Error fetching path:", error);
        alert("Error fetching path. Check console for details.");
    } finally {
        toggleLoadingState(false);
    }
}

function updateSliderValue(sliderId, outputId, scale = 1) {

    const slider = document.getElementById(sliderId);

    const output = document.getElementById(outputId);

    output.textContent = (slider.value / 100 * scale).toFixed(2);

    slider.addEventListener('input', () => {

        output.textContent = (slider.value / 100 * scale).toFixed(2);

    });

}

// Initialize sliders

updateSliderValue('slopeRange', 'slopeValue', 5);       // now shows 0.00–5.00 (alpha)

updateSliderValue('localOptimalityRange', 'alphaValue', 1);

updateSliderValue('sharedLengthRestrictionRange', 'gammaValue', 1);

updateSliderValue('lengthRestrictionRange', 'epsilonValue', 1); 