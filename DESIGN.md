# Study design

Written December 13, 2026, after downloading the bankruptcy files and previewing the layout of three of them (which showed national totals and a few districts), and **before** computing any result by state group.

## Question
Since sports prediction markets became available nationwide in 2025, have signs of gambling harm in states without legal sports betting moved the same way as in states with it?

## What this design can and cannot show
Prediction markets opened in nearly every state at about the same time, so there is no unexposed comparison group. The design measures whether the two groups' harm indicators **diverged** after 2025. It cannot measure the total harm caused by prediction markets. Similar movement could mean both groups were harmed, or neither was.

## State groups
| Group | Definition | States |
|---|---|---|
| None | No legal sports betting | AL AK CA GA HI ID MN OK SC TX UT (11) |
| Retail only | In-person or tribal only | MS MT NE NM ND SD WA WI (8) |
| Online, mature | Online betting launched by January 2022 | 20, including DC |
| Online, recent | Launched after January 2022 | 12 |

The main comparison is **None vs. Online, mature**. Recent adopters are left out of it because earlier research finds financial harm appearing about two years after legalization, so their own sportsbook effects could land in 2025-26 and be mistaken for a prediction-market pattern.

## Outcomes
1. **Nonbusiness bankruptcy filings** by state and quarter, 2022Q1-2026Q3 (US Courts Table F-2, three-month). A slow-moving measure of severe financial distress. Most filings have nothing to do with gambling.
2. **Google searches for gambling-addiction help** by state and half-year, 2022-2026 (Google Trends). Expected to respond faster. This is the primary outcome once collected.

## Model
`log(outcome) = state effects + period effects + b * (None x Post)`, with Post starting 2025Q1. Standard errors are clustered by state, and p-values are also computed by randomly reassigning group labels.

- b > 0: harm signs grew faster in states without legal betting.
- b near 0: the groups moved together.
- "Moved together" is claimed only if the whole 90% confidence interval lies within +/-10%. Otherwise a null result is reported as inconclusive. The 10% margin is the size of the bankruptcy effect of online legalization reported in press coverage of Hollenbeck, Larsen and Proserpio.

## Checks fixed in advance
Event study against 2024Q4 with a joint pre-trend test; state-specific linear trends; state-by-season effects; Chapter 7 only; all online states as the comparison (except Missouri, which launched in December 2025); dropping states where sports contracts were restricted (NV, MI, WA, LA); 2025 and 2026 separately; leaving out one state at a time; retail-only states as a second comparison.

## Law sources
- [Fox News/OutKick legal guide](https://www.foxnews.com/outkick-betting/where-is-sports-betting-legal), updated November 12, 2026
- [SportsHandle guide](https://sportshandle.com/sports-betting/), November 19, 2026
- [CBS Sports prediction-market tracker](https://www.cbssports.com/prediction/news/prediction-market-legal-states/), December 10, 2026

The guides differ on Louisiana's launch (coded January 2022) and on whether online betting is currently operating in Delaware and Florida (both coded online, recent).

## Addendum: Google search rules
Written December 13, 2026, after receiving the exports and viewing the file headers (including each file's top three states) and the distribution of values by period, but **before** computing any result by state group.

- **Search:** gambling addiction + gamblers anonymous + gambling help + gambling hotline. Ten half-year periods, the last ending November 30, 2026.
- **Scale:** Google sets the top state in each period to 100. Taking logs and including period effects removes that scale, so the estimate reflects relative movement between groups, never the national level.
- **Blanks:** the main model keeps only states with values in all ten periods. All available states are used as a check.
- **January-June 2026 outlier:** one state scores 100 and the median is 20, so rounding is coarse. The period stays in the main model and is dropped as a check. A second check redraws every value within its rounding range 500 times.
- **Base period:** July-December 2024. Other checks and the +/-10% rule are the same as for bankruptcy.
- **Kalshi searches** are descriptive only: they show whether interest reached no-betting states.
