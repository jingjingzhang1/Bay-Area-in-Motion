"""Build the offline HF4 tract map: python -m src.analysis.hf4_animated_map."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import folium
import pandas as pd
from branca.element import Element, MacroElement
from jinja2 import Template
from shapely.geometry import shape

from src.data.clean_wac_rac import tract_totals
from src.utils.config import BAY_AREA_COUNTIES, OUTPUT_DIR, RAW_DIR, WAC_RAC_TRACTS, YEARS

LEAFLET = {
    "js": "db49d009c841f5ca34a888c96511ae936fd9f5533e90d8b2c4d57596f4e5641a",
    "css": "a7837102824184820dfa198d1ebcd109ff6d0ff9a2672a074b9a1b4d147d04c6",
}


def boundaries():
    path = RAW_DIR / "vital_signs/Vital_Signs__Population_-_Tracts_20261028.geojson"
    geo = json.loads(path.read_text())
    ids = []
    for feature in geo["features"]:
        props = feature["properties"]
        key = props["tract_geoid"]
        if len(key) != 11 or not key.isdigit() or BAY_AREA_COUNTIES[key[:5]] != props["county"]:
            raise ValueError(f"Invalid tract or county: {key}")
        geometry = feature["geometry"]
        polygon = shape(geometry)
        if geometry["type"] != "MultiPolygon" or polygon.is_empty or not polygon.is_valid:
            raise ValueError(f"Invalid source tract polygon: {key}")
        feature["properties"] = {"id": key, "county": props["county"]}
        ids.append(key)
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate boundary GEOID")
    return geo, ids


def observations(ids):
    clean = pd.read_csv(WAC_RAC_TRACTS, dtype={"tract_geoid": str})
    if set(clean.year) != set(YEARS) or clean.duplicated(["year", "tract_geoid"]).any():
        raise ValueError("Unexpected years or duplicate tract-year")
    frames = []
    for year in YEARS:
        saved = clean.loc[clean.year.eq(year)].set_index("tract_geoid")
        if set(saved.index) != set(ids):
            raise ValueError(f"Boundary and processed tract IDs differ in {year}")
        columns = []
        for kind in ["wac", "rac"]:
            name = kind.upper()
            raw = tract_totals(kind, year)[0][name]
            if not raw.index.isin(ids).all():
                raise ValueError(f"Unmapped raw {kind} tract in {year}")
            pd.testing.assert_series_equal(raw.sort_index(), saved.loc[raw.index, name].sort_index(),
                                           check_dtype=False)
            columns.append(raw.reindex(ids))
        frame = pd.concat(columns, axis=1)
        net = frame.WAC - frame.RAC
        available = net.dropna()
        pd.testing.assert_series_equal(available, saved.loc[available.index, "net_change"],
                                       check_names=False, check_dtype=False)
        frames.append([[None if pd.isna(v) else int(v) for v in row]
                       for row in frame.itertuples(index=False, name=None)])
        print(f"{year}: {len(available)} paired counts, {net.isna().sum()} missing balances")
    return frames


def leaflet_asset(ext, cache):
    path = cache / f"leaflet-1.9.4.{ext}"
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        data = urlopen(f"https://unpkg.com/leaflet@1.9.4/dist/leaflet.{ext}", timeout=30).read()
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != LEAFLET[ext]:
        raise ValueError(f"Unexpected Leaflet {ext} digest")
    if not path.exists():
        path.write_bytes(data)
    return data.decode()


def main():
    geo, ids = boundaries()
    frames = observations(ids)
    atlas = folium.Map(tiles=None, zoom_snap=.1, prefer_canvas=False,
                       attribution_control=False, min_zoom=6, max_zoom=17)
    atlas._id = "hf4"  # Stable element ID for reproducible standalone output.
    atlas.default_js = []
    atlas.default_css = []
    root = atlas.get_root()
    cache = Path.home() / ".cache/bay-area-in-motion"
    for ext, tag in [("css", "style"), ("js", "script")]:
        root.header.add_child(Element(f"<{tag}>" + leaflet_asset(ext, cache) + f"</{tag}>"))
    template = Path(__file__).with_name("hf4_map.html.j2").read_text()
    # Render the layout and map logic separately so Leaflet is initialized first.
    layout = Template(template)
    root.html.add_child(Element(str(layout.module.layout())))
    controls = MacroElement()
    controls._template = layout
    payload = json.dumps([geo, frames], separators=(",", ":"), allow_nan=False)
    root.html.add_child(Element('<script type="application/json" id="hf4-data">' + payload + "</script>"))
    atlas.add_child(controls)
    html = root.render()
    if len(html.encode()) >= 50_000_000:
        raise ValueError("Map exceeds 50 MB")
    output = OUTPUT_DIR / "maps/hf4_net_jobs_animated.html"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html)
    print(f"{output.name}: {len(html.encode()):,} bytes")


if __name__ == "__main__":
    main()
