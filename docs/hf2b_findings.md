# H3 · Where did the Bay Area’s job balance shift across earnings bands?

Across the nine Bay Area counties, the high-earnings workplace surplus grew by 97,645 jobs between the 2017–2019 and 2022–2023 annual averages. Surpluses in both lower bands narrowed. San Francisco accounted for about 52% of the regional high-earnings increase.

## Measure and data

For each county and earnings band, subtract jobs assigned to residents’ home locations (Residence Area Characteristics, RAC) from jobs assigned to workplace locations (Workplace Area Characteristics, WAC). A positive balance means the area hosts more jobs in that band than its residents hold. Each year has equal weight within its period. Regional counts sum across all nine counties.

The U.S. Census Bureau predefines the LODES categories using fixed monthly earnings thresholds. CE01 covers $1,250 or less, CE02 covers $1,251–$3,333, and CE03 covers more than $3,333. The same dollar thresholds apply throughout 2017–2023. [Census LODES technical documentation, WAC and RAC file layouts](https://lehd.ces.census.gov/data/lodes/LODES8/LODESTechDoc8.3.pdf) · [Official California LODES files](https://lehd.ces.census.gov/data/lodes/LODES8/ca/)

## Regional trends

![Regional net-job balances by earnings band and period, with RAC jobs encoded by circle area](../outputs/figures/hf2b_earnings_trends.png)

**Figure 1.** Each point shows the nine-county mean annual workplace-minus-residence job balance for one earnings band in 2017–2019, 2020–2021 or 2022–2023. Circle area is proportional to the mean annual number of jobs held by residents in that band across the nine counties. The size legend uses the same scale for all bands and periods.

The CE03 surplus rose from 167,619 to 205,444 to 265,264 jobs. From the first period to the last, the CE01 surplus fell from about 16,358 to 10,378 and CE02 from 51,204 to 40,954. The shrinking CE01 circles also show that residents held fewer jobs classified in the lowest nominal band.

## High-earnings geography

![Pre- and post-period high-earnings balances in all nine counties](../outputs/figures/hf2b_high_earnings_counties.png)

**Figure 2.** The tick and dot show each county’s mean annual CE03 balance in 2017–2019 and 2022–2023. Counties are ordered by their later balance. Values left of zero indicate that residents held more high-earnings jobs than the county hosted.

San Francisco’s surplus rose from about 198,644 to 249,358 and Santa Clara’s from 113,598 to 143,479. Alameda gained about 20,757 yet still ended with a small deficit of roughly 1,672. Contra Costa had the largest later deficit, at 114,536 jobs.

## Differences across bands within counties

![Signed changes in mean annual job balances for nine counties and three bands](../outputs/figures/hf2b_county_changes.png)

**Figure 3.** Each cell subtracts the 2017–2019 mean annual balance from the 2022–2023 mean for the same county and band. Blue marks an increase and red a decrease. All cells share one zero-centered scale and labels are rounded to whole jobs.

San Francisco paired the largest CE03 increase (+50,714) with the largest CE02 decrease (−14,902). Solano showed the opposite pattern, gaining about 4,251 in CE02 while its CE03 balance fell by 18,288. These within-county differences disappear in a comparison limited to high-earnings jobs.

## Caveats and follow-up

Inflation and nominal wage growth can move jobs across a fixed dollar cutoff even when purchasing power is unchanged. These counts describe jobs by workplace and residence. They cannot identify unique workers, trace individual commutes or measure physical attendance. County totals can also hide offsetting neighborhood changes. The period comparison alone cannot isolate a pandemic effect or distinguish job relocation, residential moves and earnings reclassification.

At tract level, compare changes in WAC and RAC separately within San Francisco and Solano to determine which side of the balance drove their contrasting shifts. Compare those patterns with ACS work-from-home shares, rent burden and a measure of jobs reachable by transit. Align tract boundaries and observation periods, and assess these relationships as associations.

## Reproduce

Run `python -m src.analysis.hf2b_charts` from the repository root. The figures use the HF2a county period means in `outputs/tables/hf2a_county_period_means.csv`, derived from the processed 2017–2023 tract WAC/RAC data.
