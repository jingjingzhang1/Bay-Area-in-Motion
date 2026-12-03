"""Two self-contained story maps: python -m src.visualization.story_maps

1. population_twinkle_map.html: tract dots that play on their own, 2017-2023. Dots resize and
   recolour with population and flash when a tract moves to a new population category.
2. job_center_flows_map.html: pick a year. Job-center circles fade in first, then commute flows
   (home area to work area) draw in. Changing the year cross-fades the layers.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.load_data import iter_od
from src.utils.config import OUTPUT_DIR, TABLES_DIR, YEARS
from src.visualization import hero_map as hm

HERE = Path(__file__).parent
CELL_LON, CELL_LAT = 0.07, 0.055      # about 6 km grid cells for the flow lines
TOP_FLOWS = 320                       # largest cell-to-cell flows drawn per year
TOP_JC_FLOWS = 360                    # largest home-area-to-job-center flows drawn per year
OUT = {"pop": OUTPUT_DIR / "maps/population_twinkle_map.html",
       "flows": OUTPUT_DIR / "maps/job_center_flows_map.html",
       "remote": OUTPUT_DIR / "maps/remote_work_map.html"}


def shared_payload():
    geo, ids, point, pop, wac, rac, bal, typ = hm.load_tracts()
    outlines, centers = hm.county_shapes(geo)
    pop_cls, pop_breaks = hm.quantile_class(pop)
    lon = np.array([p.x for p in point])
    lat = np.array([p.y for p in point])
    summary = [{"year": y, "counts": [int((typ[:, j] == k).sum()) for k in range(3)],
                "pop": int(np.nansum(pop[:, j]))} for j, y in enumerate(YEARS)]
    return dict(geo=geo, ids=ids, lon=lon, lat=lat, pop=pop, wac=wac, rac=rac, typ=typ, pop_cls=pop_cls,
                pop_breaks=pop_breaks, outlines=outlines, centers=centers, summary=summary)


def cell_index(lon, lat):
    return list(zip(np.floor(lon / CELL_LON).astype(int), np.floor(lat / CELL_LAT).astype(int)))


def flows_by_year(ids, lon, lat, wac, rac):
    """Largest cell-to-cell commute flows (home cell -> work cell) for each year, with a cross-county flag."""
    cell_of = dict(zip(ids, cell_index(lon, lat)))
    county_of = {i: i[:5] for i in ids}
    weight = (wac + rac).mean(axis=1)
    cells = sorted(set(cell_of.values()))
    slot = {c: k for k, c in enumerate(cells)}
    wsum, xsum, ysum = np.zeros(len(cells)), np.zeros(len(cells)), np.zeros(len(cells))
    for i, tid in enumerate(ids):
        k = slot[cell_of[tid]]
        w = max(weight[i], 1.0)
        wsum[k] += w; xsum[k] += w * lon[i]; ysum[k] += w * lat[i]
    centroids = [[round(xsum[k] / wsum[k], 4), round(ysum[k] / wsum[k], 4)] for k in range(len(cells))]
    keep = set(ids)
    result = {}
    for year in YEARS:
        parts = [c.groupby(["h_tract", "w_tract"], as_index=False)["S000"].sum() for c in iter_od(year)]
        d = pd.concat(parts).groupby(["h_tract", "w_tract"], as_index=False)["S000"].sum()
        d = d[d.h_tract.isin(keep) & d.w_tract.isin(keep)]
        d["o"] = d.h_tract.map(lambda t: slot[cell_of[t]])
        d["d"] = d.w_tract.map(lambda t: slot[cell_of[t]])
        d["cross"] = (d.h_tract.str[:5] != d.w_tract.str[:5]) * d.S000
        g = d[d.o != d.d].groupby(["o", "d"], as_index=False)[["S000", "cross"]].sum().nlargest(TOP_FLOWS, "S000")
        result[year] = [[int(r.o), int(r.d), int(r.S000), int(r.cross >= r.S000 / 2)] for r in g.itertuples()]
        print(year, "flows kept:", len(g), "largest:", int(g.S000.max()))
    return centroids, result


def arc_quotas(weights, total):
    """Split `total` arcs across groups in proportion to `weights` (largest-remainder rounding)."""
    w = np.asarray(weights, float)
    raw = total * w / w.sum()
    out = np.floor(raw).astype(int)
    for k in np.argsort(-(raw - out))[: total - out.sum()]:
        out[k] += 1
    return out.tolist()


def job_center_flows(ids, lon, lat, typ):
    """Commutes into job centers, per year.

    Each flow is (home cell, home tract type, job-center tract) -> commuters, so the map can end the
    arc on top of the job-center column and colour it by the kind of area people commute from.
    Also returns, per year, the share of in-region commutes by home type x work type (3 x 3).
    """
    cell_of = dict(zip(ids, cell_index(lon, lat)))
    cells = sorted(set(cell_of.values()))
    slot = {c: k for k, c in enumerate(cells)}
    centroids = []
    for c in cells:
        members = [k for k, t in enumerate(ids) if cell_of[t] == c]
        centroids.append([round(float(lon[members].mean()), 4), round(float(lat[members].mean()), 4)])
    index = {t: k for k, t in enumerate(ids)}
    flows, mix = {}, {}
    for j, year in enumerate(YEARS):
        kind = dict(zip(ids, typ[:, j]))
        parts = [c.groupby(["h_tract", "w_tract"], as_index=False)["S000"].sum() for c in iter_od(year)]
        d = pd.concat(parts).groupby(["h_tract", "w_tract"], as_index=False)["S000"].sum()
        d = d[d.h_tract.isin(index) & d.w_tract.isin(index)].copy()
        d["hk"] = d.h_tract.map(kind)
        d["wk"] = d.w_tract.map(kind)
        table = d.pivot_table(index="hk", columns="wk", values="S000", aggfunc="sum").reindex(index=range(3), columns=range(3)).fillna(0)
        mix[str(year)] = (table / table.values.sum() * 100).round(2).values.tolist()
        jc = d[(d.wk == 2)].copy()
        jc["o"] = jc.h_tract.map(lambda t: slot[cell_of[t]])
        jc = jc[jc.o != jc.w_tract.map(lambda t: slot[cell_of[t]])]
        g = jc.groupby(["o", "hk", "w_tract"], as_index=False)["S000"].sum()
        # Give each home type a share of the arcs equal to its share of commuters into job centers,
        # so the colours on the map match the real mix (largest flows within each type).
        share = jc.groupby("hk")["S000"].sum().reindex(range(3)).fillna(0)
        quota = arc_quotas(share.to_numpy(), TOP_JC_FLOWS)
        g = pd.concat([g[g.hk == k].nlargest(quota[k], "S000") for k in range(3)])
        flows[str(year)] = [[int(r.o), int(r.hk), index[r.w_tract], int(r.S000)] for r in g.itertuples()]
        print(year, "job-center flows kept:", len(g), "largest:", int(g.S000.max()))
    return centroids, flows, mix


def county_wfh():
    day = pd.read_csv(TABLES_DIR / "daytime_county.csv")
    out = []
    for y in YEARS:
        v = day[(day.year == y)].work_from_home_pct.dropna()
        out.append(None if v.empty else round(float(v.mean()), 1))
    return out


def county_wfh_table():
    """County work-from-home share (ACS B08301) by year; None where the ACS has no estimate."""
    day = pd.read_csv(TABLES_DIR / "daytime_county.csv")
    table = {}
    for name, rows in day.groupby("county_name"):
        by_year = rows.set_index("year").work_from_home_pct
        table[name] = [None if y not in by_year.index or pd.isna(by_year[y]) else round(float(by_year[y]), 1) for y in YEARS]
    return table


def build(template_name, payload, target):
    shared = (HERE / "story_shared.js").read_text()
    aids = (HERE / "map_aids.js").read_text()
    html = (HERE / template_name).read_text()
    html = html.replace("/*__SHARED__*/", shared).replace("/*__MAP_AIDS__*/", aids).replace("/*__DATA__*/null", json.dumps(payload, separators=(",", ":"), allow_nan=False))
    if len(html.encode()) > 20_000_000:
        raise ValueError(f"{target.name} exceeds 20 MB")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html)
    print(f"{target.name}: {len(html.encode()):,} bytes")


def main():
    s = shared_payload()
    base = {"years": YEARS, "outlines": s["outlines"], "centers": s["centers"], "lon": [round(x, 4) for x in s["lon"]],
            "lat": [round(x, 4) for x in s["lat"]], "summary": s["summary"]}
    pop = dict(base, pop=np.nan_to_num(s["pop"]).astype(int).tolist(), cls=s["pop_cls"].tolist(),
               breaks=[int(b) for b in s["pop_breaks"]])
    build("population_twinkle.html.j2", pop, OUT["pop"])
    centroids, flows, mix = job_center_flows(s["ids"], s["lon"], s["lat"], s["typ"])
    share = pd.read_csv(TABLES_DIR / "od_cross_county_share.csv").set_index("year")["pct_cross_county"]
    jc = dict(base, wac=np.nan_to_num(s["wac"]).astype(int).tolist(), type=s["typ"].tolist(), cells=centroids,
              jflows=flows, mix=mix, cross_share=[float(share[y]) for y in YEARS], wfh=county_wfh())
    jc["ids"] = s["ids"]
    build("job_center_flows.html.j2", jc, OUT["flows"])
    remote = {"years": YEARS, "outlines": s["outlines"], "centers": s["centers"],
              "counties": sorted(s["centers"]), "wfh": county_wfh_table()}
    build("remote_work.html.j2", remote, OUT["remote"])


if __name__ == "__main__":
    main()
