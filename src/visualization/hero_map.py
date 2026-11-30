"""Build the hero map: python -m src.visualization.hero_map

One self-contained HTML page (no external libraries, no tile server) that shows
every Bay Area census tract as a glowing dot for 2017-2023. A year slider and
four views (job-center type, population, jobs, net jobs) let the reader watch
tracts change colour and size. Tracts that change type pulse ("twinkle").
Commute corridors, remote-work share and headline numbers update with the year.
"""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

from src.utils.config import OUTPUT_DIR, PROCESSED_DIR, TABLES_DIR, YEARS

SHAPES = PROCESSED_DIR / "vital_signs_shapefile/vital_signs_population_tracts.shp"
TYPOLOGY = TABLES_DIR / "ck1a_job_center_typology.csv"
TYPES = ["Bedroom Community", "Balanced Area", "Job Center"]
NET_BREAKS = [-0.5, -0.15, 0.15, 0.5]  # balance_index cut points for the net-jobs view
OUTPUT = OUTPUT_DIR / "maps/hero_map.html"
# Farallon Islands: uninhabited wildlife refuge in the Pacific (population 0). LODES still places 130-190 workers'
# homes there, which looks like a data artifact, and it would draw a lone dot in the ocean.
OMIT = {"06075980401"}
TEMPLATE = Path(__file__).with_name("hero_map.html.j2")


def quantile_class(values, bins=5):
    """Class 0..bins-1 using breaks pooled over all years, so colours are comparable across years."""
    flat = pd.Series(np.asarray(values, dtype=float).ravel()).dropna()
    breaks = flat.quantile(np.linspace(0, 1, bins + 1)[1:-1]).to_numpy()
    out = np.full(np.shape(values), -1, dtype=int)
    arr = np.asarray(values, dtype=float)
    ok = ~np.isnan(arr)
    out[ok] = np.searchsorted(breaks, arr[ok], side="right")
    return out, breaks


def load_tracts():
    geo = gpd.read_file(SHAPES)
    geo = geo.rename(columns={"tract_geoi": "id"})
    geo["id"] = geo["id"].astype(str)
    geo = geo.to_crs(4326)
    typ = pd.read_csv(TYPOLOGY, dtype={"tract_geoid": str})
    ids = sorted(geo["id"])
    if len(ids) != 1765 or set(ids) != set(typ.tract_geoid):
        raise ValueError("Boundary and typology tract IDs differ")
    ids = [i for i in ids if i not in OMIT]
    typ = typ[~typ.tract_geoid.isin(OMIT)]
    geo = geo.set_index("id").loc[ids]
    point = geo.geometry.representative_point()
    pop = np.column_stack([geo[f"pop_{y}"].to_numpy(float) for y in YEARS])
    cols = {}
    for key, name in [("wac", "WAC"), ("rac", "RAC"), ("bal", "balance_index"), ("typ", "tract_type")]:
        wide = typ.pivot(index="tract_geoid", columns="year", values=name).loc[ids, YEARS]
        cols[key] = wide
    if cols["typ"].isna().any().any():
        raise ValueError("Missing tract type")
    typ_code = cols["typ"].apply(lambda s: s.map({t: i for i, t in enumerate(TYPES)})).to_numpy(int)
    return geo, ids, point, pop, cols["wac"].to_numpy(float), cols["rac"].to_numpy(float), \
        cols["bal"].to_numpy(float), typ_code


def county_shapes(geo):
    merged = geo.dissolve(by="county")
    rings, centers = [], {}
    for name, row in merged.iterrows():
        shape = row.geometry.simplify(0.0006)
        parts = list(shape.geoms) if shape.geom_type == "MultiPolygon" else [shape]
        rings.append({"name": name, "rings": [[[round(x, 4), round(y, 4)] for x, y in p.exterior.coords]
                                              for p in parts if p.area > 1e-5]})
        c = row.geometry.centroid
        centers[name] = [round(c.x, 4), round(c.y, 4)]
    return rings, centers


def county_stats():
    day = pd.read_csv(TABLES_DIR / "daytime_county.csv", dtype={"county_fips": str})
    stats = {}
    for year in YEARS:
        sub = day[day.year == year]
        stats[year] = {r.county_name: {"wfh": None if pd.isna(r.work_from_home_pct) else round(r.work_from_home_pct, 1)}
                       for r in sub.itertuples()}
    return stats


def corridors():
    table = pd.read_csv(TABLES_DIR / "od_top_county_corridors.csv")
    out = []
    for _, row in table.iterrows():
        a, b = row["corridor"].split(" to ")
        out.append({"from": a, "to": b, "flow": [int(row[str(y)]) for y in YEARS]})
    return out


def earnings_share(wac_by_band):
    """Bay-wide share of workplace jobs in each Census earnings band, per year."""
    return [[round(v, 4) for v in row] for row in wac_by_band]


def main():
    geo, ids, point, pop, wac, rac, bal, typ = load_tracts()
    jobs_cls, jobs_breaks = quantile_class(wac)
    pop_cls, pop_breaks = quantile_class(pop)
    net_cls = np.searchsorted(NET_BREAKS, np.nan_to_num(bal), side="right")
    net_cls[np.isnan(bal)] = -1
    flips = np.zeros_like(typ)
    flips[:, 1:] = (typ[:, 1:] != typ[:, :-1]).astype(int)

    lodes = pd.read_csv(PROCESSED_DIR / "lodes_wac_rac_tracts_2017_2023.csv",
                        dtype={"tract_geoid": str})
    bands = lodes.groupby("year")[["WAC_CE01", "WAC_CE02", "WAC_CE03"]].sum()
    share = bands.div(bands.sum(axis=1), axis=0).loc[YEARS].to_numpy()

    summary = []
    for j, year in enumerate(YEARS):
        moved = {}
        if j:
            for a in range(3):
                for b in range(3):
                    n = int(((typ[:, j - 1] == a) & (typ[:, j] == b)).sum())
                    if a != b and n:
                        moved[f"{a}{b}"] = n
        summary.append({"year": year,
                        "counts": [int((typ[:, j] == k).sum()) for k in range(3)],
                        "jobs": int(np.nansum(wac[:, j])), "pop": int(np.nansum(pop[:, j])),
                        "moved": moved})

    county_names = sorted(geo["county"].unique())
    outlines, centers = county_shapes(geo)
    data = {
        "years": YEARS,
        "types": TYPES,
        "counties": county_names,
        "tracts": {
            "id": ids,
            "county": [county_names.index(c) for c in geo["county"]],
            "lon": [round(p.x, 4) for p in point], "lat": [round(p.y, 4) for p in point],
            "pop": np.nan_to_num(pop).astype(int).tolist(),
            "wac": np.nan_to_num(wac).astype(int).tolist(),
            "rac": np.nan_to_num(rac).astype(int).tolist(),
            "type": typ.tolist(), "flip": flips.tolist(),
            "cls_pop": pop_cls.tolist(), "cls_jobs": jobs_cls.tolist(), "cls_net": net_cls.tolist(),
        },
        "breaks": {"pop": [int(b) for b in pop_breaks], "jobs": [int(b) for b in jobs_breaks]},
        "outlines": outlines, "centers": centers,
        "county_stats": county_stats(), "corridors": corridors(),
        "earnings_share": earnings_share(share), "summary": summary,
    }
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False)
    html = TEMPLATE.read_text().replace("/*__DATA__*/null", payload)
    if len(html.encode()) >= 20_000_000:
        raise ValueError("Hero map exceeds 20 MB")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html)
    print(f"{OUTPUT.name}: {len(html.encode()):,} bytes, {len(ids)} tracts")


if __name__ == "__main__":
    main()
