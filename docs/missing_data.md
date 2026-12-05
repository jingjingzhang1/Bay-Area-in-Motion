# Missing Data and Dark Data: Bay Area in Motion

## Overview

This document explains five missing-data and data-quality issues we can count in our files, followed by four gaps we cannot count. We identify the number of affected records, the type and cause of dark data, possible bias, and our decision to drop, flag, or leave values blank.

The counts below refer to different datasets and geographic units. They should not be added together.

Each case is labeled with one of the five dark-data types used in the course (after Hand, *Dark Data*): **Type 1**, data we know are missing; **Type 2**, data we don't know are missing; **Type 3**, choosing just some cases; **Type 4**, self-selection; **Type 5**, missing what matters.

## 1. Missing 2020 ACS 1-Year Data

**Affected records:** 9 county-year records (one for each Bay Area county in 2020).

**Course type:** Type 1, data we know are missing. We know exactly which county-years are absent and why.

**Dark-data type and reason:** Data unavailable because of a disruption in official data publication. The Census Bureau did not release the standard 2020 ACS 1-year estimates.

**Possible bias:** Without 2020 observations, we cannot directly measure county-level changes during the first year of COVID-19 using this ACS series. Comparing 2019 with 2021 may hide short-term changes and make the pandemic transition appear smoother than it actually was.

**Handling decision:** We leave 2020 ACS 1-year observations missing rather than interpolate them or substitute another dataset. We do not interpret missing values as zero.

## 2. Missing Napa County Data, 2021–2022

**Affected records:** 2 county-year records, one in 2021 and one in 2022, in the ACS B08301 dataset.

**Course type:** Type 1, data we know are missing. The ACS marks these two estimates as unpublished.

**Dark-data type and reason:** Unavailable or unpublished estimates. Napa County's B08301 values are not published for these two years. Census missing-value codes were converted to missing values during data cleaning.

**Possible bias:** Excluding Napa from regional calculations reduces geographic coverage. If Napa's commuting and work-from-home patterns differed from those of the other counties, regional estimates based only on available counties may be biased. The direction cannot be established from the missing observations.

**Handling decision:** We retain the Napa county-year records but leave the affected commuting and work-from-home fields blank (`NaN`). We do not replace them with zero or invent estimates.

## 3. Seven Water Census Tracts

**Affected records:** 7 water tracts identified in the geographic validation data. The broader geographic reference contains 1,772 tracts, including 1,765 land tracts.

**Course type:** Type 3, choosing just some cases. Leaving these tracts out is our decision.

**Dark-data type and reason:** Geographic non-applicability rather than ordinary missing survey responses. These water tracts have zero resident population and are not appropriate units for residential population-based analysis.

**Possible bias:** Including zero-population water tracts in tract-level summaries may distort geographic coverage and produce undefined per-resident ratios. Removing them means our tract-level results describe land tracts rather than every tract polygon.

**Handling decision:** We exclude these seven water tracts from land-based population analyses and keep their identification documented in `data/processed/acs_validation/acs_only_7_water_tracts.csv`. They should not be confused with other zero-population records reported by separate validation checks.

## 4. Census Tracts With Fewer Than 500 Residents

**Affected records:** 11 tracts reported in `tract_validation.json`.

**Course type:** Type 3, choosing just some cases. We choose to leave these tracts out of per-resident ratios.

**Dark-data type and reason:** Low-population and small-denominator data limitations. These tracts have population estimates below 500, making per-resident indicators potentially unstable.

**Possible bias:** Small changes in the numerator or denominator can produce large changes in per-resident ratios. If these tracts are excluded from an analysis, results may underrepresent sparsely populated areas.

**Handling decision:** We flag tracts with fewer than 500 residents and leave their per-resident ratios blank. We do not automatically remove them from every dataset or treat their population as zero.

## 5. Large Margins of Error (MOE)

**Affected records:** 3 tracts with resident-population relative MOE greater than 50%, as reported in `tract_validation.json`.

**Course type:** Type 3, choosing just some cases. The ACS surveys a sample of households, so estimates carry sampling error.

**Dark-data type and reason:** Statistical uncertainty in survey-based estimates. The ACS population estimates have large margins of error relative to their estimated values.

**Possible bias:** These estimates may be too imprecise for reliable tract-level comparisons. Treating them as exact values could exaggerate spatial differences or apparent changes.

**Handling decision:** We flag population estimates with relative MOE above 50%. These observations require caution in interpretation and should not be presented as equally precise as estimates with smaller MOEs. The available MOE describes resident-population uncertainty, not uncertainty for the complete daytime-population proxy or LODES employment counts.

## Work the records cannot fully describe

The five cases above can be counted or flagged in our files. The three gaps below can affect a tract or county even when every field contains a value. The project tables do not identify the affected workers or the number of missing workdays.

### Employment outside covered payrolls

**Course type:** Type 2, data we don't know are missing. Independent work leaves no payroll record, so we cannot tell how many jobs are missing in any tract.

LODES draws primarily on state unemployment insurance wage records and also includes most federal civilian jobs through a separate source. An unincorporated freelancer’s own-account work leaves no employee wage record. The same applies to a gig performed as an independent contractor. A gig paid as covered employee work can appear, and a person who freelances alongside a covered job can appear through that job. [Census documentation on LODES coverage and federal employment](https://lehd.ces.census.gov/doc/help/onthemap/FederalEmploymentInOnTheMap.pdf)

For H1, counting only covered primary jobs understates the scale of employment relative to all work. A tract with many independent businesses can look less job-rich, but the direction of bias in the regional concentration statistic depends on where omitted jobs cluster. For H3, adding omitted workplace jobs would raise WAC; adding jobs held by residents would raise RAC. A county’s WAC − RAC could therefore rise, fall or stay the same. Contractor earnings and their locations are absent, so we cannot assign those jobs to a monthly earnings band or tell which band’s surplus is most affected.

### Work done away from the recorded establishment

**Course type:** Type 5, missing what matters. LODES measures where a job is registered; daytime population needs where the worker is.

LODES locates a job at its associated business establishment. The record does not say whether the worker traveled there on a particular day. Consider a San Francisco employee working from home in Contra Costa: the job stays on the San Francisco side of the ledger that day. The LODES daytime proxy can consequently put too many people in the office district and too few in the residential area. When home and office are in the same county, a shift visible at neighborhood scale can disappear in the county totals. [Census OnTheMap FAQ on employment location and remote work](https://lehd.ces.census.gov/applications/help/onthemap/faqs.html)

In H2, San Francisco’s lower ACS-based daytime estimate in 2023 is consistent with that mechanism. The difference also reflects survey uncertainty and differences in worker coverage. Neither source tracks daily attendance, so subtracting the two estimates cannot isolate the number working remotely.

### A hybrid week summarized by one answer

**Course type:** Type 5, missing what matters. One "usual" answer leaves out the days a hybrid worker spends at home.

The ACS asks where a person worked during the reference week and how they usually got to work. Its commuting measures summarize the primary job, workplace and usual travel mode. On a multimodal commute, the mode covering the greatest distance is reported. The work-from-home category can miss a person who drove to the office on three days and worked at home on two. Conversely, someone usually working at home can still make office trips. [Census ACS commuting questions and workplace geography](https://www.census.gov/topics/employment/commuting/about/faq.html) · [Census report on measuring home-based work](https://www.census.gov/content/dam/Census/library/publications/2023/acs/acs-52.pdf)

For H2, the published share can understate how many workers did *any* work from home. It gives no count of remote days per worker. Without that distribution, the tables cannot tell us the share of all workdays spent at home, the size of the understatement in hybrid participation, or the resulting correction to a particular county’s daytime proxy.

## Limitations and Interpretation

The five measurable gaps and the three coverage and location limits above affect the analysis in different ways. Some observations were never published, some geographic units are not applicable to residential analysis, and others are available but statistically unreliable.

Our approach is to preserve valid observations, identify limitations explicitly, and avoid treating missing values as zeros. We do not use interpolation to create unavailable ACS observations. We also avoid claiming that missingness has a known positive or negative effect when the available evidence cannot establish its direction.

The validation report separately identifies four zero-resident-population tracts. This count should not be added to the seven water tracts without checking whether the geographic populations and datasets overlap.

## Data Sources and Validation

- `docs/data_notes.md` — cleaning decisions and data limitations.
- `data/processed/acs_cleaning/` — cleaned ACS county-level data.
- `data/processed/acs_validation/tract_validation.json` — tract population and MOE validation.
- `data/processed/acs_validation/acs_only_7_water_tracts.csv` — seven water tracts.
- `src/data/clean_acs_county.py` — ACS county cleaning.
- `src/data/clean_acs_tract.py` — ACS tract population cleaning.

**Scope note:** The 11 low-population tracts and 3 high-relative-MOE tracts are validation counts for the resident-population dataset. They should not be interpreted as counts of all missing or unreliable observations across every year and variable in the project.

### Who answers the survey

**Course type:** Type 4, self-selection, and limited here. Answering the ACS is required by law, and the Census Bureau weights responses to adjust for households that do not respond. LODES comes from administrative payroll records, so no one chooses to be included. Some groups are still harder to reach, which is part of why ACS margins of error matter.
