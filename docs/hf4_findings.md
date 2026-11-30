# HF4 · Bay Area Net Job Balance by Census Tract, 2017–2023

[Open the standalone animated map](../outputs/maps/hf4_net_jobs_animated.html). Download the HTML and open it in a browser to use the year slider, Play and Pause. Hover or select a tract for its two component counts.

## Data and Methodology

The map covers nine Bay Area counties on a single set of 1,765 tract polygons from MTC Vital Signs. Each observation is a tract and calendar year. WAC counts primary jobs by workplace location; RAC counts primary jobs by residence location. Subtract RAC from WAC within the same tract and year. We aggregate California JT01/S000 C000 counts from Census blocks to their 11-digit 2020 tract GEOIDs and check each observed count against the project’s cleaned tract table. Each processed year matches the boundary IDs exactly, without duplicate tract-years or polygons. The map uses the original polygon coordinates at full precision in all seven frames. [U.S. Census Bureau California LODES files](https://lehd.ces.census.gov/data/lodes/LODES8/ca/) · [Repository boundary source](../data/raw/vital_signs/Vital_Signs__Population_-_Tracts_20261028.geojson)

The upstream cleaning routine zero-fills absent sides of an outer join. Here a tract needs both raw counts to receive a balance. A missing side stays missing in the tooltip; the other side remains available. Of 12,355 mapped tract-years, 12,340 have paired counts. Missing balances by year from 2017 through 2023 are **5, 5, 4, 0, 0, 0 and 1**. Four WAC and eleven RAC tract-years have no contributing block row on that side. All fifteen corresponding cells in the cleaned table read zero. Absence from a sparse release alone cannot establish why no row was published. HF4 marks the side as unavailable under its paired-record rule. Other project tables that use upstream zeros can therefore have different totals. For period comparisons below, use only tracts with all seven balances and give each year equal weight within its period.

## Classification and Justification

The map uses **symmetric, pooled magnitude classes with rounded percentile breaks**. Across all paired tract-years, the 25th, 75th and 90th percentiles of absolute net jobs are approximately 816, 1,912 and 2,858. Round these to 800, 1,900 and 2,900 jobs. Apply the same four magnitude ranges separately to each sign in every year: 1–800, 801–1,900, 1,901–2,900 and 2,901 or more. Zero has its own neutral ivory class. Missing balances are gray.

Blue denotes a residence surplus and orange a workplace surplus, with darker shades for larger magnitudes. Absolute breaks make equal-sized surpluses and deficits comparable. Observed balances range from −4,604 to +93,074; an equal-width scale across that range would compress many residential tracts into a single class. The open-ended outer classes keep moderate differences visible. Using exact percentiles instead of rounded breaks changes the shade of 167 of 12,340 paired observations (1.35%). No sign or zero crossing changes. The darkest orange includes 1,085 observations and the darkest blue 120. Use the tooltip for comparisons within those tails; their common color hides considerable variation.

## Figure Caption

**Bay Area Net Job Balance by Census Tract, 2017–2023.** Each annual frame subtracts residence-based primary jobs from workplace-based primary jobs. Orange shows workplace surpluses, blue shows residence surpluses, ivory marks an observed balance of zero, and gray indicates an unavailable balance. Boundaries, thresholds and colors are fixed across all seven frames.

## Key Findings

Of 1,760 tracts with seven observed balances, **351 stayed positive and 1,296 stayed negative every year**. The strongest 2023 workplace surplus occurred in San Francisco tract **06075011700**. Its balance rose from +87,976 in 2017 to +91,179 in 2019, fell to +85,028 in 2021, then reached +93,074 in 2023. Santa Clara County tract **06085505006** followed a similar sequence, from +62,065 in 2017 through +58,607 in 2021 to +72,689 in 2023.

Among the 1,760 tracts with paired WAC and RAC counts in both 2017 and 2023, **41 went from positive to negative and 39 from negative to positive**. Santa Clara County tract **06085508101** fell from +25,737 in 2017 to +670 in 2018, then crossed below zero in 2021 and ended at −396. San Francisco tract **06075030101** rose from −1,744 in 2017 to +16,849 in 2023, crossing from −1,648 in 2020 to +14,628 in 2021. Endpoint counts describe net transitions and can miss reversals between endpoints.

The 2020–2021 San Francisco jump is concentrated in the workplace records. Tract WAC rose from 479 to 16,520 (+16,041), while RAC fell from 2,127 to 1,892 (−235). One continuously identified workplace block, **060750301012006**, rose from 43 to 16,160 (+16,117), exceeding the whole tract’s WAC gain because other blocks declined in aggregate. The tract ID, block prefix and displayed boundary remain constant. The records do not distinguish actual hiring from changes in establishment reporting or workplace assignment. Treat this as a recorded location shift pending independent establishment evidence.

| Geography and coverage | Pre, 2017–19 | During, 2020–21 | Post, 2022–23 |
| --- | ---: | ---: | ---: |
| Nine counties, 1,760 complete tracts | +218,741 | +250,922 | +307,014 |
| San Francisco, 241 complete tracts | +255,118 | +268,627 | +287,174 |
| East Bay (Alameda and Contra Costa), 618 complete tracts | −126,018 | −129,694 | −114,834 |
| Oakland city, block-to-place totals | +11,501 | +15,326 | +19,260 |
| San Jose city, block-to-place totals | −62,069 | −49,523 | −56,899 |

Values are mean annual net jobs, rounded to whole jobs. The two city rows use the existing LODES block-to-place table to respect municipal boundaries where tracts cross city limits. Oakland lies within the East Bay; the rows overlap geographically. [City-level source table](../outputs/tables/hy2a_city_2017_2023.csv)

## Meaning

San Francisco’s growing aggregate surplus coexisted with 169 continuously negative tracts and 48 continuously positive ones. A few exceptionally large workplace centers can outweigh many residential neighborhoods. San Jose’s citywide deficit narrowed during 2020–21 and widened again afterward, while the tract series separately show large surpluses in parts of Santa Clara County. The East Bay also carried a deficit across all three periods, with 469 persistently negative tracts and 112 persistently positive ones. Oakland’s rising surplus shows why a two-county total alone gives an incomplete picture.

## Caveats

WAC − RAC measures a balance of job locations. It cannot identify commute origins and destinations, days spent on site or real-time daytime population. The modifiable areal unit problem (MAUP) matters here: merging adjacent residential and workplace tracts can cancel large balances, and tract geography need not follow city boundaries. The map covers the supplied Vital Signs polygon footprint. Unmapped geography has no implied value. Period summaries omit five incomplete tracts, while each annual map shows all available observations. The periods are descriptive; their timing cannot establish a pandemic effect. Large single-year jumps merit checks for workplace geocoding and reporting changes.

## Follow-up

Examine the workplace and residence series separately in the two sign-switching tracts. Cross-check abrupt changes with establishment records, then compare persistent job centers with LODES origin–destination flows, ACS work-from-home shares and transit access. Aggregate the same complete tracts to county or neighborhood groupings to quantify how the geography changes the apparent concentration.

## Reproduction

From the repository root with the project requirements installed, run `python -m src.analysis.hf4_animated_map`. The first build retrieves Leaflet 1.9.4 JavaScript and CSS and verifies their SHA-256 hashes; subsequent builds reuse verified local copies. Folium embeds the library, boundary geometry and annual counts in a single HTML. Viewing the finished file requires no server, online tiles or network access.
