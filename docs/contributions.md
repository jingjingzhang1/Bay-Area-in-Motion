# Contributions

Who did what, in two parts: the midterm checkpoint (through November 2, 2026) and the final project (November 3 to December 15, 2026). File paths point to the code or data each person wrote or prepared. The use of AI tools is described at the end. GitHub's contributor count is based on number of commits, so it does not reflect the amount of work: uploading files one at a time through the GitHub website creates one commit per file.

## Midterm checkpoint (through November 2)

### Jingjing Zhang
- Downloaded and cleaned the LODES origin-destination data for 2017–2023 and the block crosswalk, with a row-count log (`src/data/clean_od.py`)
- Commuting corridor analysis and validation of the OD data against WAC/RAC and ACS (`src/analysis/od_corridors.py`, `src/analysis/validation.py`)
- Set up the GitHub repository: folder structure, README and `requirements.txt`
- Consolidated all members' code into one structure and a single pipeline entry point (`src/main.py`): unified file names, removed duplicate county ACS code, and wrote the WAC/RAC cleaning and tract ACS functions in their current form (`src/data/clean_wac_rac.py`, `src/data/clean_acs_tract.py`)
- Tract-to-city spatial join and city-level daytime table (`src/data/clean_tiger.py`, `city_daytime` in `src/analysis/daytime_population.py`)
- Reprojected the shared water layer to the project CRS; organized data into `data/raw/` and `data/processed/`; removed duplicate uploads
- Uploaded the OD raw and processed data; ran the full pipeline end to end and committed the output tables and figures
- Reviewed and merged 8 of the 10 pull requests
- Revised the proposal after mentor feedback and planned and assigned team tasks
- Report: Data section

### Hanzhen Yu
- ACS 1-year county, place and block-group cleaning and the shared Census API client (`src/data/clean_acs_county.py`, `clean_acs_places.py`, `clean_acs_blockgroups.py`, `census_api.py`), with tests
- MTC Vital Signs data and converter (`src/data/convert_vital_signs.py`); county daytime population merge
- Uploaded ACS and Vital Signs raw and processed data; county ACS snapshot so the pipeline runs without a Census API key
- Population change map, drawn in ArcGIS Pro from the project's processed data (made outside the code pipeline; included in the submission ZIP)
- Report: Methods; assembled the midterm report

### Chiahao Ku
- TIGER/Line 2020 boundaries and block-to-place assignment; 2019–2023 tract, city and county maps
- ACS 2017 county tables with margins of error and the ACS 5-year tract population (original scripts later consolidated into `src/data/clean_acs_county.py` and `clean_acs_tract.py`)
- Work-from-home and LODES vs ACS daytime population charts (`src/visualization/plot_acs.py`)
- Uploaded ACS raw and processed data; merged 2 pull requests
- Tested the full pipeline (`python -m src.main`) and helped get it running end to end
- Report: Early Results

### Happy Feng
- Cleaned LODES WAC/RAC for 2017–2023 and checked tract IDs against TIGER 2020 (method in `src/data/clean_wac_rac.py`); uploaded the WAC/RAC raw data and cleaned tract table
- Built the shared map water layer and `add_water()` helper (`src/data/clean_water.py`, `src/visualization/maps.py`)
- County daytime population trend chart, LODES-based vs ACS-only (`plot_county_daytime_trend` in `src/visualization/plot_acs.py`)
- Report: Research Question and Plan to Finish

## Final project (November 3 to December 15)

### Jingjing Zhang

**Project website (GitHub Pages).** Built the full project website, starting from Chiahao's placeholder page (`docs/index.html`, `docs/assets/style.css`):
- Page structure that follows the hypotheses (overview, data and methods, job centers, remote work, earnings, scale, limits, conclusion), with a side menu that highlights the section in view
- "Results at a glance": four headline findings in plain language
- Embedded every team figure and interactive map, with click-to-interact maps so page scrolling never gets stuck inside a map, collapsible panels for evidence tables and the threshold check, and a layout that works on phones
- Wrote the descriptions for each section: overview and motivation, the data descriptions (coverage, granularity, type, format and source for each dataset), the cleaning-decisions table with a reason and an alternative for each step, why 2017 to 2023, why San Joaquin, how census blocks add up to tracts, cities and counties, the projection (EPSG:26910) and boundary consistency, the 1.25 job-center rule and how MTC refers to job centers, ACS margins of error, map classification, figure captions and read-outs, the dark-data table in Limits, follow-up questions and the conclusion
- Added citation links from our MTC mentor's feedback (HHI, LODES earnings bands, how census geographies nest, Plan Bay Area)
- Kept the GitHub language bar from counting generated map files (`.gitattributes`)

**Interactive maps** (`src/visualization/story_maps.py` and its HTML templates):
- Animated tract population map at the top of the site, with still previews (`hero_map.py`, `hero_previews.py`)
- 3D job-center and commute-flow map: column height shows the size of each job center, nearby columns merge so they do not overlap, and commute arcs land on the column tops, colored by the type of area the workers come from and drawn in proportion to all commuters
- Rotatable 3D remote-work map of the county work-from-home share, with drag-to-rotate, pan and zoom
- North arrow and scale bar on both 3D maps (`map_aids.js`)

**New analyses, tables and charts** (each with tests):
- Workers commuting into and out of each county, and its chart (`inbound_outbound.py`, `plot_inbound_outbound.py`)
- Count of tracts that changed job-center class by county, 2017 vs 2023 (`job_center_flips.py`)
- 90% margins of error for the ACS shares and sums, with error bars on the H2 charts (`acs_moe.py`)
- San Joaquin residents working in the Bay Area, to justify the comparison county (`san_joaquin_commuters.py`)
- County net-job breakdown and evidence for the largest tract gains and losses (`tract_job_shifts.py`); area names on the tract gain/loss chart (`plot_od.py`)
- Who commutes into job centers, and Santa Clara's commuting shift (`commute_by_area_type.py`)
- How many tracts cross city lines, and how many jobs a whole-tract rule would misplace (`city_assignment_check.py`)
- Normalized MAUP comparison: change as a percent of each unit's size (`maup.py`)

**Figures to course standards.** Reviewed every chart against the course's visualization guidance: shared colorblind-safe style with direct line labels (`chart_style.py`), restyled Chiahao's three charts, rebuilt the work-from-home chart as one small panel per county, descriptive titles on nine charts with the findings kept in the captions, and stated the map classification scheme.

**Code and reproducibility.**
- Moved the large raw origin-destination files out of the repository and added a download script (`download_lodes.py`)
- Fixed the earnings-band indentation bug in WAC/RAC cleaning and regenerated the tract table (`clean_wac_rac.py`)
- Copy step for site figures (`sync_site_figures.py`) and the walkthrough notebook, saved after a full Restart and Run All (`notebooks/final_analysis.ipynb`)
- Code guide for every module (`src/README.md`); `requirements.txt` now lists every import

**Reviewing and coordination.**
- Reviewed 15 teammate pull requests, checked their numbers and sources, and requested fixes where needed
- Went through the GSI's midterm comments, turned them into a task list and split it among the team
- Checked the project against the course labs, lectures, final-project guidance and submission checklist, and led the fixes
- Prepared questions for the MTC mentor meeting and added her feedback to the site

### Hanzhen Yu
- Rebuilt the Vital Signs population-change map in Python (#12)
- H2 county and city comparison tables of the LODES and ACS daytime estimates (`src/analysis/hy2a.py`; #16, #17)
- Added San Joaquin County to the H2 comparison, with its ACS loader (`src/data/clean_san_joaquin_acs.py`; #25)
- The three H2 charts, grouped by the direction of each county's gap (`src/visualization/plot_h2.py`)
- H2 final report: what the results mean, caveats, correlations and follow-up (`reports/Hypothesis 2 - Final Results.md`; #41)

### Chiahao Ku
- Job-center typology: classified every tract as job center, balanced area or bedroom community (`src/analysis/job_centers.py`; CK1a, #13)
- Threshold sensitivity check with lenient and strict rules (`src/analysis/job_center_sensitivity.py`; CK1b, #20)
- MAUP comparison across county, city and tract scales (`src/analysis/maup.py`; CK3, #19)
- Job concentration trends and three case-study areas (`job_concentration.py`, `ck2_case_studies.py`; CK2, #23)
- Interactive job-center classification map (`src/visualization/job_center_interactive.py`; CK4a and CK4b, #22, #32)
- Set up GitHub Pages with the first placeholder page (CK7, #14)
- Website text on why tracts, cities and counties and the WAC/RAC ratio, the commuting-corridor read-out and the San Francisco MAUP example (#46)

### Happy Feng
- **H3:** Compared net jobs across three monthly earnings bands and made three charts showing regional trends and county differences.
- **HF4:** Built the animated tract-level job balance map for 2017–2023 and fixed the layout so the playback controls and year slider stay visible.
- **Improve #5:** Explained how missing jobs, employer addresses and hybrid work affect the estimates in the missing-data guide and the website’s Limits section.
- **HF6:** Ran the project from a fresh clone, corrected the WAC/RAC row-count logs and checked all seven years against the source files.
- **HF7:** Designed the one-page exhibition handout and revised it after mentor feedback to feature the project map and H2 and H3 charts.

## Use of AI tools

As the syllabus allows, the team used generative AI tools (including Claude) for coding help and first drafts of some text, including parts of the website, the interactive maps and the analysis scripts. Every member reviewed, edited and verified the AI-assisted work they submitted, checked the numbers against our own tables, and can explain the code they are responsible for.
