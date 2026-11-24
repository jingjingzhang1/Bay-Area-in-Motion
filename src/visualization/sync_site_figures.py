"""Copy the final figures used by the website from outputs/figures/ to docs/figures/.

GitHub Pages serves only docs/, so the site cannot read outputs/. Run this after a figure
changes, then commit docs/figures/:
    python -m src.visualization.sync_site_figures
"""
import shutil

from src.utils.config import FIGURES_DIR, PROJECT_ROOT

SITE_FIGURES = [
    "fig_h2_remote_work_before_after.png",
    "fig_h2_daytime_estimates_by_county.png",
    "fig_h2_acs_minus_lodes_by_county.png",
]


def sync_site_figures(names=SITE_FIGURES):
    target = PROJECT_ROOT / "docs" / "figures"
    target.mkdir(parents=True, exist_ok=True)
    for name in names:
        source = FIGURES_DIR / name
        if not source.exists():
            print(f"MISSING {source}; run `python -m src.main figures` first")
            continue
        shutil.copy2(source, target / name)
        print("copied", name)


if __name__ == "__main__":
    sync_site_figures()
