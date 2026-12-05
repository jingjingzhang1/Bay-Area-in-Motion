"""Copy the figures and maps used by the website into docs/.

GitHub Pages serves only docs/, so the site cannot read outputs/. Figures go from
outputs/figures/ to docs/figures/ and maps from outputs/maps/ to docs/maps/. Run this after a
figure or map changes, then commit the copies:
    python -m src.visualization.sync_site_figures
"""
import shutil

from src.utils.config import FIGURES_DIR, OUTPUT_DIR, PROJECT_ROOT

SITE_FIGURES = [
    "fig_h2_remote_work_before_after_categories.png",
    "fig_h2_daytime_estimates_by_county_categories.png",
    "fig_acs_wfh_share_by_county_categories.png",
    "fig_ck1b_job_center_sensitivity.png",
    "fig_ck2_concentration_trends.png",
    "fig_ck2_case_study_trends.png",
    "fig_ck3_maup_scale_comparison.png",
    "fig_inbound_outbound_by_county.png",
    "fig_od_top_corridors_by_year.png",
    "fig_lodes_tract_gain_loss.png",
    "hf2b_earnings_trends.png",
    "hf2b_high_earnings_counties.png",
    "hf2b_county_changes.png",
]
# The job-center map is written straight into docs/maps/ by its own script.
SITE_MAPS = ["hf4_net_jobs_animated.html", "job_center_flows_map.html", "remote_work_map.html"]


def copy_files(names, source_dir, target_dir):
    target_dir.mkdir(parents=True, exist_ok=True)
    for name in names:
        source = source_dir / name
        if not source.exists():
            print(f"MISSING {source}; rebuild it first (see the README)")
            continue
        shutil.copy2(source, target_dir / name)
        print("copied", name)


def sync_site_figures(names=SITE_FIGURES, maps=SITE_MAPS):
    copy_files(names, FIGURES_DIR, PROJECT_ROOT / "docs" / "figures")
    copy_files(maps, OUTPUT_DIR / "maps", PROJECT_ROOT / "docs" / "maps")


if __name__ == "__main__":
    sync_site_figures()
