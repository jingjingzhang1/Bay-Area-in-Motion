# Code guide: `src/`

A high-level map of the code: what each module does, its main functions, and where its results show up.
Run everything from the project root. Setup, data downloads and tests are in the [main README](../README.md).

```
python -m src.main             # clean -> analyze -> figures
python -m src.main clean       # data cleaning only
python -m src.main analyze     # tables in outputs/tables/
python -m src.main figures     # charts in outputs/figures/
```

`src.main` runs the cleaning modules plus `od_corridors`, `validation`, `daytime_population`, `job_centers`, `earnings_balance`, `hy2a`, `plot_h2`, `plot_od` and the population and coverage maps. Every other module runs on its own, for example `python -m src.analysis.maup`; each one says how at the top of its file.

## How the pieces fit

```
data/raw/ --> src/data/ (download, clean) --> data/processed/
                                                   |
                                  src/analysis/ (tables) --> outputs/tables/
                                                   |
                       src/visualization/ (charts, maps) --> outputs/figures/, outputs/maps/
                                                   |
                       sync_site_figures --> docs/ (the GitHub Pages website)
```

Hypotheses on the website: **H1** job centers, **H2** remote work and daytime population, **H3** earnings bands.

## `utils/`: shared settings

| Module | What it does | Main functions |
|---|---|---|
| `config.py` | Every path, file name, year list and county code. All paths are relative to the project root. | `raw_od_path`, `od_path` |
| `helpers.py` | Output folders, row counts, chart style and saving. | `make_output_dirs`, `count_rows`, `save_figure`, `add_caption` |

## `data/`: download and clean

| Module | What it does | Main functions |
|---|---|---|
| `download_lodes.py` | Downloads the raw LODES origin-destination files, which are too big for GitHub. | `download_od_year` |
| `load_data.py` | Reads raw and cleaned files; geographic IDs are always read as text to keep leading zeros. | `load_wac_rac`, `load_acs_county`, `iter_od` |
| `census_api.py` | Census API client with a local cache; keeps the API key out of files. | `clean_counts`, `add_coverage` |
| `clean_wac_rac.py` | LODES WAC (jobs by workplace) and RAC (jobs by residence) blocks added up into one tract table. | `tract_totals`, `clean_wac_rac` |
| `clean_od.py` | LODES block crosswalk, and origin-destination (commute) files trimmed to the nine counties. | `clean_crosswalk`, `clean_od`, `od_row_log` |
| `clean_acs_county.py` | County ACS 1-year panel: population, resident workers, work from home, workers by workplace. | `clean_acs_county` |
| `clean_acs_tract.py` | Tract population from the 2023 ACS 5-year table B01003, checked against Vital Signs. | `clean_acs_tract`, `check_against_vital_signs` |
| `clean_san_joaquin_acs.py` | ACS county tables for the San Joaquin comparison. | `load_san_joaquin_acs` |
| `clean_tiger.py` | TIGER/Line 2020 tract and city boundaries. | `load_bay_tracts`, `load_places`, `tract_to_place` |
| `clean_water.py` | Bay, ocean and lake layer drawn on every map. | `clean_water` |
| `clean_acs_places.py`, `clean_acs_blockgroups.py` | City and block-group ACS coverage (`--extras` only). | `clean_acs_places`, `clean_acs_blockgroups` |
| `convert_vital_signs.py` | Exports the Vital Signs population layer to a shapefile. | `convert` |

## `analysis/`: tables

| Module | What it answers | Main functions | Used on the site |
|---|---|---|---|
| `job_centers.py` | Classifies each tract as job center, balanced area or bedroom community (WAC/RAC 1.25 / 0.80 rule). | `classify_job_centers` | H1 |
| `job_center_sensitivity.py` | Does the trend hold with a lenient or strict threshold? | `classify` | H1 threshold check |
| `job_center_flips.py` | How many tracts changed class, 2017 vs 2023, by county. | `county_flip_table` | H1 county table |
| `job_concentration.py` | Did jobs become less concentrated? (top-10% share, HHI) | (script) | H1 |
| `ck2_case_studies.py`, `ck2_case_study_figures.py` | Job trends in three case-study areas. | `distance_km` | H1 |
| `tract_job_shifts.py` | County net-job breakdown and evidence for the largest tract gains and losses. | `county_net_jobs`, `job_shift_pairs` | H1 read-out |
| `od_corridors.py` | County-to-county commuting corridors and largest tract pairs. | `county_corridors`, `top_corridors` | H1 |
| `inbound_outbound.py` | Workers commuting into and out of each county. | `inbound_outbound` | H1 |
| `commute_by_area_type.py` | Who commutes into job centers; Santa Clara's commuting shift. | `area_type_mix`, `santa_clara_flows` | H1 |
| `daytime_population.py` | Daytime population estimates for counties and tracts. | `county_daytime`, `tract_daytime`, `tract_net_change` | H2 |
| `hy2a.py` | County and city panels, with cities added up from census blocks. | `aggregate_blocks`, `write_daytime_comparison` | H2, scale |
| `acs_moe.py` | 90% margins of error for ACS shares and sums. | `share_moe`, `sum_moe`, `moe_table` | H2 |
| `san_joaquin_commuters.py` | San Joaquin residents working in the Bay Area. | `commuters` | H2 (why San Joaquin) |
| `earnings_balance.py` | Net jobs by earnings band, per year and per period. | `build_tables` | H3 |
| `maup.py` | The same change at county, city and tract scale. | `compare_scale`, `add_relative_change` | Scale |
| `city_assignment_check.py` | How many tracts cross city lines; what a whole-tract rule would misplace. | `whole_tract_cost` | Data and methods |
| `validation.py` | Ballpark checks of the OD data against WAC/RAC and ACS. | `validate_vs_wac_rac`, `validate_vs_acs` | Data and methods |
| `hf4_animated_map.py` | Builds the animated tract net-jobs map (template `hf4_map.html.j2`). | `main` | H3 map |
| `hf2b_charts.py` | The three earnings-band charts. | `trends`, `county_levels`, `county_changes` | H3 |

## `visualization/`: charts, maps and the site

| Module | What it makes | Main functions |
|---|---|---|
| `story_maps.py` | The 3D job-center and commute-flow map and the rotatable 3D remote-work map. It computes the data; the templates (`*.html.j2`, `map_aids.js`, `story_shared.js`) only draw. | `job_center_flows`, `county_wfh`, `build` |
| `hero_map.py`, `hero_previews.py` | The animated population map at the top of the site, and its still previews. | `main` |
| `job_center_interactive.py` | The job-center classification map. | (script) |
| `plot_h2.py` | The three H2 charts. | `plot_county_estimates_by_category`, `plot_remote_work_by_category`, `plot_wfh_share_by_category` |
| `plot_od.py`, `plot_inbound_outbound.py` | Commuting corridors, tract gains and losses, inbound vs outbound. | `plot_top_corridors`, `plot_tract_gain_loss`, `draw` |
| `plot_acs.py`, `plot_acs_coverage.py`, `plot_population_change.py` | ACS checks, data-coverage charts and the Vital Signs population map. | `plot_lodes_vs_acs`, `plot_population_change` |
| `chart_style.py`, `maps.py` | Shared colorblind-safe palette, direct labels, source lines; water layer for maps. | `apply_style`, `label_line_ends`, `add_water` |
| `sync_site_figures.py` | Copies the figures and maps the website uses into `docs/`. | `sync_site_figures` |

Every function has its full description in the module itself.
