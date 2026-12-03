import pandas as pd

from src.analysis.city_assignment_check import whole_tract_cost


def test_whole_tract_cost_counts_split_tracts_and_misplaced_jobs():
    blocks = pd.DataFrame({
        "tract_geoid": ["A", "A", "A", "B", "B"],
        "stplc": ["city1", "city1", "city2", "city3", "city3"],
        "jobs": [60, 20, 20, 50, 0],
    })
    out = whole_tract_cost(blocks)
    assert out["tracts"] == 2
    assert out["tracts_in_more_than_one_place"] == 1      # only tract A crosses a line
    assert out["jobs"] == 150
    # Tract A goes whole to city1 (80 of its 100 jobs), so its 20 city2 jobs are misplaced.
    assert out["jobs_misplaced_by_best_whole_tract_rule"] == 20
    assert out["pct_jobs_misplaced"] == round(100 * 20 / 150, 1)
