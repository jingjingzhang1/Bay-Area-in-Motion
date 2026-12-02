"""Still previews of the two top-of-site maps: python -m src.visualization.hero_previews

The site shows these images first so readers can scroll past the maps; the interactive
map loads only when they choose to explore it. Needs Playwright with Chromium
(pip install playwright && python -m playwright install chromium).
"""
from playwright.sync_api import sync_playwright

from src.utils.config import OUTPUT_DIR, PROJECT_ROOT

MAPS = {
    "hero_jobs_preview.jpg": "job_center_flows_map.html",
    "hero_remote_preview.jpg": "remote_work_map.html",
}
# Hide the map's own panels so the preview is just the map itself.
HIDE = "#title,#side,#dock,#foot,#legend,#tip,#note{display:none!important}"
TARGET = PROJECT_ROOT / "docs" / "figures"


def main(year="2023"):
    TARGET.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 820}, device_scale_factor=1)
        for image, html in MAPS.items():
            page.goto((OUTPUT_DIR / "maps" / html).resolve().as_uri())
            page.wait_for_timeout(800)
            page.get_by_role("button", name=year, exact=True).click()
            page.wait_for_timeout(2600)
            page.add_style_tag(content=HIDE)
            page.wait_for_timeout(300)
            page.screenshot(path=str(TARGET / image), type="jpeg", quality=82,
                            clip={"x": 150, "y": 60, "width": 1100, "height": 700})
            print("wrote", image)
        browser.close()


if __name__ == "__main__":
    main()
