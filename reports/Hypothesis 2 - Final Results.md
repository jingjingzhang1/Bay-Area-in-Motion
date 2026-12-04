# Hypothesis 2 — Daytime population and work from home

H2 asks whether the rise in working from home after 2020 helps explain why employer-based LODES and worker-reported ACS daytime population estimates diverged. The direction can depend on whether a county is home to the worker or to the employer.

The comparison retains the nine Bay Area counties and adds San Joaquin County as a neighboring comparison area; San Joaquin is not one of the MTC Bay Area counties. References to the Bay Area below still mean the original nine counties.

## How we estimate daytime population

Both estimates start with the same ACS resident population for the county and year.

- **ACS daytime estimate** = resident population **+** workers who report working in the county **−** workers who live in the county, regardless of where they report working.
- **LODES daytime estimate** = resident population **+** primary jobs recorded at workplaces in the county **−** primary jobs held by people who live in the county, regardless of where those jobs are recorded.

The gap is **ACS minus LODES**. A positive number means ACS estimates a larger daytime population. A negative number means LODES estimates a larger one.

## Meaning

The share of resident workers reporting that they worked from home rose in all nine Bay Area counties from 2019 to 2023. San Francisco, San Mateo, and Santa Clara are major Bay Area tech and office job centers. [MTC Vital Signs jobs by industry](https://vitalsigns.mtc.ca.gov/indicators/jobs-by-industry)

If someone who used to commute from Marin to a San Francisco office starts working from home, ACS can count the worker at their home location while LODES can still record the job at the San Francisco office. That would push **ACS minus LODES down in San Francisco and up in Marin**.

**San Francisco shows the clearest pattern.** Its ACS daytime estimate fell from **1,150,041 to 987,724** (−162,317), while its LODES estimate fell from **1,149,236 to 1,091,752** (−57,484). The ACS estimate of workers at San Francisco workplaces fell by **155,381**, while LODES recorded **22,691 fewer primary jobs** at those workplaces. The daytime estimates were nearly equal in 2019. By 2023, ACS was **104,028 below LODES**.

**Santa Clara and San Mateo show different versions of the pattern.** In Santa Clara, the ACS workplace-worker estimate fell by **27,602** while LODES primary jobs by workplace rose by **19,520**. Its daytime gap flipped from **+10,339 to −27,187**, consistent with the proposed shift. In San Mateo, the ACS workplace-worker estimate fell by **9,833** while LODES primary jobs by workplace rose by **2,099**. Still, its daytime gap narrowed from **−13,448 to −8,317** because the full LODES daytime estimate fell more than the ACS estimate. The daytime formulas also account for changes in the residents who hold jobs or report working.

**Alameda is a mixed case.** In 2019, LODES recorded about **111,000 Alameda residents with jobs in San Francisco** and **107,000 with jobs in Santa Clara**, alongside about **100,000 Contra Costa residents with jobs in Alameda**. Alameda was both a source of workers for other job centers and a job center itself. By 2023 its ACS workplace-worker estimate had risen, yet its full ACS daytime estimate fell and stayed below LODES. [2019 county commuting corridors](../outputs/tables/od_top_county_corridors.csv)

**Contra Costa, San Joaquin, and the northern counties generally moved toward a higher ACS estimate relative to LODES.** Contra Costa, Marin, and Sonoma moved from negative to positive gaps. Solano’s already positive gap grew, while Napa’s stayed close to its 2019 level. In Contra Costa, Marin, and Solano the ACS daytime estimate rose and the LODES estimate fell. In Sonoma both fell, with LODES falling more. These shifts are consistent with some work moving closer to home, and the county totals leave room for other explanations.

**San Joaquin provides an additional comparison.** Its work-from-home share rose from **4.2% to 9.7%** between 2019 and 2023. Its ACS-minus-LODES gap was positive in both years and widened from **+11,297 to +15,668**. Both daytime estimates increased over this period, with the ACS estimate increasing somewhat more.

According to MTC’s Vital Signs migration indicator, about **15,100 people** moved from the Bay Area to San Joaquin County between 2022 and 2023, more than to any other U.S. county. [MTC Vital Signs migration indicator](https://vitalsigns.mtc.ca.gov/indicators/migration)

According to the project’s LODES commuter table, San Joaquin residents held **81,384 primary jobs** with recorded workplaces in the nine Bay Area counties in 2019 and **92,154** in 2023. Alameda (**38,416**) and Santa Clara (**21,976**) had the largest 2023 counts. The share of these jobs paying more than $3,333 per month rose from **64.0% to 75.5%**. These counts link home and recorded workplace locations. They do not identify tech occupations or show how often workers traveled to those workplaces. [San Joaquin–Bay Area commuter table](https://github.com/jingjingzhang1/Bay-Area-in-Motion/blob/main/outputs/tables/san_joaquin_bay_area_commuters.csv)

| County | Worked from home in 2019 | Worked from home in 2023 | ACS minus LODES in 2019 | ACS minus LODES in 2023 |
| --- | ---: | ---: | ---: | ---: |
| San Francisco | 7.4% | 24.4% | +805 | −104,028 |
| Santa Clara | 4.9% | 16.4% | +10,339 | −27,187 |
| San Mateo | 6.1% | 18.5% | −13,448 | −8,317 |
| Alameda | 6.6% | 20.4% | −31,511 | −35,789 |
| Contra Costa | 7.0% | 17.7% | −20,765 | +1,729 |
| Marin | 14.0% | 26.3% | −6,469 | +4,655 |
| Napa | 6.3% | 12.9% | +5,447 | +5,505 |
| Solano | 4.9% | 11.1% | +467 | +16,199 |
| Sonoma | 8.1% | 15.1% | −780 | +4,798 |
| San Joaquin (comparison) | 4.2% | 9.7% | +11,297 | +15,668 |

Across the ten comparison counties, the unweighted Pearson correlation between the 2023 resident work-from-home share and the 2019–2023 change in ACS minus LODES was **−0.32**. Excluding San Francisco, it was **+0.25**. For the original nine Bay Area counties alone, the corresponding correlations are **−0.34** overall and **+0.21** without San Francisco. For this comparison, each year’s gap is expressed as a percentage of that year’s ACS estimate. The work-from-home share describes where workers live, which helps explain why a single regional correlation can miss the distinction between workers’ home counties and their employers’ counties.

## Caveats

**This shows association, not cause.** The ten county totals and the nine-county Bay Area commuting corridors cover workers across industries. They cannot identify which former commuters switched to remote work or whether the change was concentrated in tech. Job losses, changes in industry mix, and employer reporting practices could also affect the gap. ACS records usual commuting mode, so it can miss some hybrid work. Both daytime estimates are proxies for how many people are present. The charts use point estimates, without propagating ACS margins of error to the gaps, shares, or correlations.

There is no standard 2020 ACS 1-year release, so both daytime proxies have a break in 2020 because both require ACS resident population. Napa lacks published ACS resident-worker estimates in 2021 and 2022, leaving its ACS proxy and the difference unavailable in those years. All ten comparison counties have both estimates in 2019 and 2023.

## Potential Follow-up

Use 2019 county-to-county commuting flows to measure which counties sent the largest share of their resident workers to San Francisco, San Mateo, and Santa Clara. Test whether those counties saw larger increases in ACS minus LODES after 2020. Compare industry groups where the data allow and account for local employment changes. Workplace attendance data or records linking workers’ home and employer locations would help test whether the shifts reflect remote work.

## Final figures

### Figure 1 — Annual work-from-home share by county category

![Annual ACS work-from-home shares in three panels grouped by the 2023 daytime-estimate gap](../outputs/figures/fig_acs_wfh_share_by_county_categories.png)

The three panels share a percentage scale and show annual trends from 2017 to 2023. The lines break in 2020, when the standard ACS 1-year release was unavailable, and in 2021–2022 for Napa. Each share is the B08301 work-from-home count divided by all resident workers age 16 and older.

### Figure 2 — Daytime estimates by county category

![ACS and LODES daytime estimates for ten counties grouped by their 2023 gap](../outputs/figures/fig_h2_daytime_estimates_by_county_categories.png)

The panels use separate vertical scales. The 2023 gap defines the fixed groups used in all three figures. Alameda, San Mateo, and Santa Clara have lower ACS estimates than LODES. Contra Costa, Marin, Napa, San Joaquin, Solano, and Sonoma have higher ACS estimates. San Francisco has its own group because its 2023 gap was substantially larger.

### Figure 3 — Work from home in 2019 and 2023 by county category

![Paired work-from-home shares grouped by the direction of the 2023 daytime-estimate gap](../outputs/figures/fig_h2_remote_work_before_after_categories.png)

The same years and vertical scale apply to all three groups, so the change in work-from-home share can be compared across counties.

## Data lineage and checks

| Input | Contribution |
| --- | --- |
| [Processed Bay Area ACS 1-year county estimates](../data/processed/acs1_county_2017_2024.csv) and [San Joaquin ACS source tables](../data/raw/acs/san_joaquin/) | `B01003_001E` supplies resident population for both daytime estimates. The ACS estimate adds workplace workers (`B08604_001E`) and subtracts resident workers (`B08301_001E`). Work-from-home share uses `B08301_021E / B08301_001E`. The San Joaquin loader reads the same fields from the county's downloaded ACS files. |
| [Census LEHD LODES v8](https://lehd.ces.census.gov/data/) and [local raw files](../data/raw/lodes/) | Statewide WAC and RAC tables (`S000`, `JT01`) supply primary job counts (`C000`) by workplace and residence for 2017–2023. The Bay Area aggregation uses county IDs in the official block crosswalk. San Joaquin uses county prefix `06077` on the workplace and residence block IDs. |
| [HY2a county panel](../outputs/tables/hy2a_county_2017_2023.csv) | All three figures and the county comparisons use this 70-row panel with one row per county and year. The before-and-after chart uses the 2019 and 2023 work-from-home shares from the annual series. |
| [Ten-county daytime table](../outputs/tables/daytime_county_with_san_joaquin.csv) and [merged daytime table](../data/processed/bay_area_daytime_population_merged.csv) | The first table uses the standard county schema for 2017–2023. The merged table adds five San Joaquin rows for its existing years, 2018–2019 and 2021–2023. |
| [County commuting corridors](../outputs/tables/od_top_county_corridors.csv) | The 2019 LODES primary-job counts link home counties to recorded workplace counties and provide context for Alameda's mixed role. |

The rebuild checks that the Bay Area block aggregation preserves annual job totals and reproduces the existing Bay Area county daytime estimates. It checks San Joaquin's WAC and RAC inputs for duplicate blocks and missing or negative job counts. Both daytime estimates are available for all ten counties in 2017–2019 and 2023, for nine in 2021–2022, and for zero in 2020. The same resident population cancels in ACS minus LODES. For the correlation, the gap in each year is divided by that year's ACS daytime estimate before calculating the 2019–2023 change.

Run `python -m src.analysis.hy2a` to rebuild the tables and `python -m src.visualization.plot_h2` to regenerate the three figures.
