import json
from pathlib import Path
import pandas as pd

# 1. Read existing classification data
df = pd.read_csv(
    "outputs/tables/ck1a_job_center_typology.csv",
    dtype={"tract_geoid": str}
)
df["tract_geoid"] = df["tract_geoid"].str.zfill(11)

# 2. Read census tract boundaries
path = "data/raw/vital_signs/Vital_Signs__Population_-_Tracts_20261028.geojson"
with open(path) as f:
    geo = json.load(f)

# 3. Match classifications to map areas
lookup = {
    (r.tract_geoid, str(r.year)): r.tract_type
    for r in df.itertuples(index=False)
}

features = []
for f in geo["features"]:
    tract = str(f["properties"]["tract_geoid"]).zfill(11)
    categories = {
        str(y): lookup.get((tract, str(y)), "No data")
        for y in range(2017, 2024)
    }
    features.append({
        "type": "Feature",
        "geometry": f["geometry"],
        "properties": {
            "tract": tract,
            "county": f["properties"].get("county", "Unknown"),
            "categories": categories
        }
    })

map_data = {"type": "FeatureCollection", "features": features}

# 4. Build interactive Leaflet map
html = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Bay Area Job Center Map</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>
.county-label {
    background: none;
    border: none;
    pointer-events: none;
}
.county-label span {
    display: inline-block;
    transform: translate(-50%, -50%);
    white-space: nowrap;
    font-size: 12px;
    font-weight: bold;
    color: #243447;
    text-shadow: 1px 1px 3px white,
                -1px -1px 3px white;
}
body { font-family: Arial, sans-serif; margin: 20px; }
#map { height: 75vh; width: 100%; background: #f1f5f7; }
.controls { margin: 15px 0; }
.legend { margin: 12px 0; }
.legend span { margin-right: 18px; }
.dot { display: inline-block; width: 12px; height: 12px; margin-right: 5px; }
</style>

<style>
body {
    font-family: Arial, Helvetica, sans-serif;
    background: #ffffff;
    color: #243447;
    max-width: 1440px;
    margin: 0 auto;
    padding: 28px;
    line-height: 1.6;
}

h1 {
    color: #174b68;
    font-size: 28px;
    border-bottom: 3px solid #174b68;
    padding-bottom: 14px;
}

h2 {
    color: #174b68;
    font-size: 22px;
    margin-top: 24px;
}

#map {
    border: 1px solid #d5dfe5;
    border-radius: 10px;
    overflow: hidden;
}

#playButton {
    background: #174b68;
    color: white;
    border: none;
    border-radius: 6px;
    font-weight: bold;
}

#playButton:hover {
    background: #236b8c;
}

select {
    border: 1px solid #b9c8d1;
    border-radius: 5px;
    background: white;
    color: #243447;
    padding: 8px;
}

input[type="range"],
input[type="checkbox"] {
    accent-color: #174b68;
}

#changeSummary {
    font-weight: 600;
    color: #174b68;
    margin: 5px 0;
}

@media (max-width: 600px) {
    body {
        padding: 12px;
    }

    h1 {
        font-size: 22px;
    }

    #countyTable {
        font-size: 12px;
    }

    #countyTable th,
    #countyTable td {
        padding: 5px;
    }
}
</style>

</head>
<body>
<!-- On the project site the map is embedded with ?embed=1: only the map and its controls show,
     and the site puts the county table and notes on the page itself. -->
<script>if (/[?&]embed=1/.test(location.search)) document.documentElement.classList.add("embed");</script>
<style>.embed .fullonly { display: none; } .embed body { margin: 8px; }</style>
<div class="fullonly">
<h2>Bay Area Job Center Classification, 2017–2023</h2>
<p>Explore how census tract classifications change over time.</p>
</div>

<div class="controls">
<label for="year">Year: <strong id="yearLabel">2023</strong></label>
<input id="year" type="range" min="2017" max="2023" value="2023" step="1">
<button id="playButton" type="button"
style="margin-left:12px;padding:6px 16px;cursor:pointer">
Play
</button>

<label style="display:block;margin-top:12px">
<input id="changesOnly" type="checkbox">
Highlight Classification Changes (2017–2023)
</label>
<small>When selected: red = matching changes, gray = other tracts.</small>
<div id="changeSummary"></div>
<div id="transitionControls" style="display:none;margin-top:10px">
<label for="transitionFilter">Transition:</label>
<select id="transitionFilter" style="padding:6px">
<option value="all">All changes</option>
<option>Job Center → Balanced Area</option>
<option>Job Center → Bedroom Community</option>
<option>Balanced Area → Job Center</option>
<option>Balanced Area → Bedroom Community</option>
<option>Bedroom Community → Job Center</option>
<option>Bedroom Community → Balanced Area</option>
</select>
</div>
</div>

<div id="categoryLegend" class="legend">
<span><i class="dot" style="background:#e76f51"></i>Job Center</span>
<span><i class="dot" style="background:#e9c46a"></i>Balanced Area</span>
<span><i class="dot" style="background:#2a9d8f"></i>Bedroom Community</span>
</div>

<div id="changeLegend" class="legend" style="display:none">
<span><i class="dot" style="background:#d62828"></i>Changed Classification</span>
<span><i class="dot" style="background:#cbd5e1"></i>Other Tracts</span>
</div>
<label style="display:block;margin:10px 0">
<input id="showCounties" type="checkbox" checked>
Show County Labels
</label>
<div id="map"></div>
<div class="fullonly">
<h2>Classification Changes by County</h2>
<p id="countySummary"></p>
<table id="countyTable">
<thead>
<tr>
<th>County</th>
<th>Total Tracts</th>
<th>Matching Tracts</th>
<th>Change Rate</th>
</tr>
</thead>
<tbody></tbody>
</table>
<section style="max-width:950px;margin:30px 0;
padding:24px;background:#f1f5f7;border-radius:8px">

<h2>Key Findings</h2>

<ul>
<li>134 of 1,765 census tracts (7.6%) had different
classifications in 2017 and 2023.</li>

<li>San Francisco had the highest share of changed
tracts (10.3%), followed by Sonoma (9.9%).</li>

<li>Alameda had the largest number of changed
tracts (32).</li>

<li>33 tracts stopped being Job Centers, while
27 became Job Centers.</li>

<li>Regional workplace job concentration remained
relatively stable between 2019 and 2023.</li>
</ul>

<h2>Classification Method</h2>

<p>We classify census tracts using the ratio of
workplace jobs (WAC) to residence-based jobs (RAC).</p>

<ul>
<li>Job Center: ratio of 1.25 or higher.</li>
<li>Balanced Area: ratio above 0.80 and below 1.25.</li>
<li>Bedroom Community: ratio of 0.80 or lower.</li>
</ul>

<h2>Planning Implications</h2>

<p>Local changes in employment and residential
patterns may affect transportation demand,
jobs-housing balance, and regional planning.
The map helps identify areas that may need
further investigation.</p>

<h2>Limitations and Dark Data</h2>

<p>LODES records workplace job locations rather
than actual daytime presence. Remote work,
hybrid work, students, tourists, and other
non-work activities are not fully captured.</p>

<p>Classification changes may also depend on
the selected thresholds. The transition analysis
compares 2017 and 2023 and does not capture
temporary changes between these two years.</p>

<p>These findings are descriptive and do not
establish that COVID-19 caused the changes.</p>

</section>
</div>

<style>
#countyTable {
  width: 100%;
  max-width: 850px;
  border-collapse: collapse;
  margin-bottom: 20px;
  font-size: 14px;
}
#countyTable th, #countyTable td {
  padding: 10px;
  border-bottom: 1px solid #dbe2e8;
  text-align: right;
}
#countyTable th:first-child,
#countyTable td:first-child {
  text-align: left;
}
#countyTable th {
  background: #243447;
  color: white;
}
#countyTable tr:nth-child(even) {
  background: #f1f5f7;
}
</style>

<p><small>Source: LEHD LODES8 WAC/RAC; Bay Area Census Tracts.
Classification: CK1a baseline.</small></p>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const data = __MAP_DATA__;
const nChanged = data.features.filter(f =>
  f.properties.categories["2017"] !== f.properties.categories["2023"]
).length;
document.getElementById("changeSummary").textContent =
  nChanged + " of " + data.features.length + " tracts changed classification.";
let year = "2023";
const colors = {
  "Job Center": "#e76f51",
  "Balanced Area": "#e9c46a",
  "Bedroom Community": "#2a9d8f"
};

const map = L.map("map").setView([37.8, -122.2], 9);


function style(feature) {
  const p = feature.properties;
  const category = p.categories[year];
  const transition = p.categories["2017"] + " → " + p.categories["2023"];
  const filter = document.getElementById("transitionFilter").value;
  const changed =
    p.categories["2017"] !== p.categories["2023"] &&
    (filter === "all" || transition === filter);
  const highlight = document.getElementById("changesOnly").checked;

  return {
    fillColor: highlight
      ? (changed ? "#d62828" : "#cbd5e1")
      : (colors[category] || "#cccccc"),
    color: highlight && changed ? "#7f1d1d" : "#555555",
    weight: highlight && changed ? 1.1 : 0.4,
    fillOpacity: highlight ? (changed ? 0.85 : 0.25) : 0.7
  };
}

const layer = L.geoJSON(data, {
  style: style,
  onEachFeature: function(feature, area) {
    area.on("click", function() {
      const p = feature.properties;
      const current = p.categories[year];
      area.bindPopup(
        "<b>Census Tract:</b> " + p.tract +
        "<br><b>County:</b> " + p.county +
        "<br><b>Year:</b> " + year +
        "<br><b>Category:</b> " + current +
        "<br><b>2017:</b> " + p.categories["2017"] +
        "<br><b>2023:</b> " + p.categories["2023"]
      ).openPopup();
    });
  }
}).addTo(map);

map.fitBounds(layer.getBounds());

const countyPoints = {};

layer.eachLayer(function(area) {
  const county = area.feature.properties.county;
  if (!county || county === "Unknown") return;

  const center = area.getBounds().getCenter();

  if (!countyPoints[county]) {
    countyPoints[county] = [];
  }

  countyPoints[county].push(center);
});

function median(values) {
  values.sort((a, b) => a - b);
  const middle = Math.floor(values.length / 2);
  return values.length % 2
    ? values[middle]
    : (values[middle - 1] + values[middle]) / 2;
}

const countyLabels = L.layerGroup();

Object.entries(countyPoints).forEach(([name, points]) => {
  const lat = median(points.map(p => p.lat));
  const lng = median(points.map(p => p.lng));

  L.marker([lat, lng], {
    interactive: false,
    keyboard: false,
    icon: L.divIcon({
      className: "county-label",
      html: "<span>" + name + "</span>",
      iconSize: [0, 0]
    })
  }).addTo(countyLabels);
});

countyLabels.addTo(map);

document.getElementById("showCounties")
  .addEventListener("change", function() {
    if (this.checked) {
      countyLabels.addTo(map);
    } else {
      map.removeLayer(countyLabels);
    }
  });

document.getElementById("changesOnly").addEventListener("change", function() {
  layer.setStyle(style);
  document.getElementById("categoryLegend").style.display =
    this.checked ? "none" : "block";
  document.getElementById("changeLegend").style.display =
    this.checked ? "block" : "none";
});

const slider = document.getElementById("year");
const playButton = document.getElementById("playButton");
const changesOnly = document.getElementById("changesOnly");

let timer = null;

function setYear(value) {
  year = String(value);
  slider.value = year;
  document.getElementById("yearLabel").textContent = year;
  layer.setStyle(style);
  map.closePopup();
}

function stopPlayback() {
  clearInterval(timer);
  timer = null;
  playButton.textContent = "Play";
}

playButton.addEventListener("click", function() {
  if (timer !== null) {
    stopPlayback();
    return;
  }

  if (changesOnly.checked) {
    changesOnly.checked = false;
    changesOnly.dispatchEvent(new Event("change"));
  }

  if (Number(year) >= 2023) {
    setYear(2017);
  }

  playButton.textContent = "Pause";

  timer = setInterval(function() {
    setYear(Number(year) + 1);
    if (Number(year) >= 2023) {
      stopPlayback();
    }
  }, 1000);
});

slider.addEventListener("input", function(e) {
  stopPlayback();
  setYear(e.target.value);
});

changesOnly.addEventListener("change", stopPlayback);

const transitionFilter = document.getElementById("transitionFilter");

function updateTransition() {
  const filter = changesOnly.checked ? transitionFilter.value : "all";
  const count = data.features.filter(f => {
    const c = f.properties.categories;
    const transition = c["2017"] + " → " + c["2023"];
    return c["2017"] !== c["2023"] &&
      (filter === "all" || transition === filter);
  }).length;

  document.getElementById("transitionControls").style.display =
    changesOnly.checked ? "block" : "none";

  document.getElementById("changeSummary").textContent =
    count + " of " + data.features.length +
    " tracts match the selected change.";

  layer.setStyle(style);
  map.closePopup();
}

transitionFilter.addEventListener("change", updateTransition);
changesOnly.addEventListener("change", updateTransition);
updateTransition();

function updateCountyTable() {
  const filter = changesOnly.checked
    ? transitionFilter.value : "all";

  const stats = {};

  data.features.forEach(f => {
    const p = f.properties;
    const county = p.county || "Unknown";
    const before = p.categories["2017"];
    const after = p.categories["2023"];
    const transition = before + " → " + after;

    if (!stats[county]) {
      stats[county] = {total: 0, changed: 0};
    }

    stats[county].total += 1;

    if (before !== after &&
        (filter === "all" || transition === filter)) {
      stats[county].changed += 1;
    }
  });

  const rows = Object.entries(stats).map(([county, v]) => ({
    county: county,
    total: v.total,
    changed: v.changed,
    rate: v.changed / v.total * 100
  }));

  rows.sort((a, b) => b.rate - a.rate);

  const tbody = document.querySelector("#countyTable tbody");
  tbody.replaceChildren();

  rows.forEach(r => {
    const tr = document.createElement("tr");

    [r.county, r.total, r.changed,
     r.rate.toFixed(1) + "%"].forEach(value => {
      const td = document.createElement("td");
      td.textContent = value;
      tr.appendChild(td);
    });

    tbody.appendChild(tr);
  });

  document.getElementById("countySummary").textContent =
    "2017–2023 | " +
    (filter === "all" ? "All classification changes" : filter) +
    " | Ranked by share of matching tracts";
}

transitionFilter.addEventListener("change", updateCountyTable);
changesOnly.addEventListener("change", updateCountyTable);
updateCountyTable();


</script>
</body>
</html>
"""


# Reduce coordinate precision to make the HTML smaller.
def round_coordinates(value):
    if isinstance(value, list):
        return [round_coordinates(v) for v in value]
    if isinstance(value, float):
        return round(value, 5)
    return value

for feature in map_data["features"]:
    feature["geometry"]["coordinates"] = round_coordinates(
        feature["geometry"]["coordinates"]
    )

html = html.replace(
    "__MAP_DATA__",
    json.dumps(map_data, separators=(",", ":"))
)

output = Path("docs/maps/job_center_classification.html")
output.write_text(html, encoding="utf-8")

print("Success! Created:", output)
print("Census tracts:", len(features))
print("Years: 2017–2023")
