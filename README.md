# BWM Observatory

[English](https://vito1820.github.io/bwm-observatory/) · [中文](https://vito1820.github.io/bwm-observatory/zh.html) · [Trading styles](https://vito1820.github.io/bwm-observatory/#behaviors) · [Live forecasts](https://vito1820.github.io/bwm-observatory/#live) · [Anonymous records](data/)

**Behavioral World Model** estimates how open positions change across seven Hyperliquid xyz markets. The dashboard averages individual probabilities to forecast group rates. It separates a 30-day historical replay, a live sample and an event study. The sample sizes and target populations differ.

## [Hourly forecasts](https://vito1820.github.io/bwm-observatory/#home)

The interactive globe shows hourly probabilities averaged over up to two sampled positions per market. Select a market to inspect the sample. Light pulses follow changes in public one-minute trade counts. Particles and connecting lines are illustrative. They do not map individual accounts or counterparties. The site reads published forecasts and calculates scenarios locally in the browser.

The headline is the mean probability across the latest positions sampled for the selected action. The yellow line shows forecasts and the white line shows outcomes for the same verified positions in each batch. Open points await outcomes. A slashed point marks a batch with no verifiable outcomes. An absent batch breaks the line. Times label the last forecast start in each hourly batch, in UTC.

The 24-hour comparison pools verified position observations across batches. It weights each observation equally. The coverage count compares verified observations to those that have reached the end of the hour. The gap subtracts the displayed actual share from the displayed forecast in percentage points. This measures the gap between the two group rates. Assess individual forecasts with Brier loss. Select a point to inspect its sample, or use the arrow keys and Enter.

The [forecast log](https://vito1820.github.io/bwm-observatory/#ledger) follows the selected action. The default reduction export keeps its original verification schema. Additional one-hour exports include the selected action, its probability, its binary outcome when available and its Brier loss. These actions can overlap. The two-minute log covers reductions only.

## [Scenario lab](https://vito1820.github.io/bwm-observatory/#lab)

* [Crowd risk](https://vito1820.github.io/bwm-observatory/#crowd) computes the probability that at least a chosen number of positions shrink within an hour. It combines the latest sample’s individual probabilities using a Poisson-binomial distribution. Independence is an illustrative assumption. Correlated exits can change the tail substantially. With no recent batch, the lab opens on a historical event.
* [Hedge rehearsal](https://vito1820.github.io/bwm-observatory/#hedge) starts with 100 units of equal-weight long exposure and applies a common fractional cut to predicted and observed participation in a historical event. The net gap is replay exposure minus the hypothetical hedge. It excludes additions, prices, heterogeneous position sizes and costs.
* [Strategy research](https://vito1820.github.io/bwm-observatory/#strategy) counts hits, false alarms, misses and correct negatives for a chosen reduction-rate threshold across the same 111 known historical events. This exploratory replay measures behavior only. It provides no estimate of future trading returns.
* [Crowd as data](https://vito1820.github.io/bwm-observatory/#data) exports one aggregate CSV row per event with its UTC forecast origin, market, position count, forecast and observed reduction rates, and observed count. The 111-event study and the daily replay below use different samples.

## [One trade, two paths](https://vito1820.github.io/bwm-observatory/#trace)

Choose a market to replay two anonymous accounts that traded with one another. A provided liquidity and B took it in a verified match during the interval from 0 to +2 minutes. These are roles in a single fill. Each step estimates the probability of reducing an existing position in the next two minutes. A filled dot means a reduction occurred in that interval, including a close or reversal. Lines only connect the eight discrete estimates.

Each forecast uses the frozen two-minute BWM head with a fresh prefix of that account’s history across the seven markets. The prefix ends strictly before the forecast time and covers up to seven days and 2,000 fills. The oldest timestamp is dropped at the cap. Entry cost and funding were unavailable. Each outcome uses all the account’s fills in that market during the following two minutes. The model never receives the counterparty identity. A change in probability after a match does not identify its cause.

These are selected historical examples. For each market, we screened up to six candidate maker–taker pairs and kept the first with full coverage at eight successive forecast times. This selection uses coverage after the match, so these traces cannot measure predictive accuracy. The public data contain only rounded probabilities and coarse outcomes in relative time. Live identifiers last one batch. The two-minute and one-hour live forecasts share a starting time and remain separate from the rolling historical examples.

## Market replay

[Daily aggregates](market.json) cover 350,036 hourly position observations from September 18 through October 17, 2026 UTC. These are repeated observations of existing positions. The retrospective cohort was previously studied. No live observations are included.

| Outcome within an hour | Observed | BWM | Daily error, BWM | Daily error, time-of-week baseline |
|---|---:|---:|---:|---:|
| Reduce | 1.39% | 1.55% | 0.233 | 0.378 |
| Add | 0.64% | 0.63% | 0.101 | 0.140 |
| Close | 1.09% | 1.16% | 0.175 | 0.376 |
| Reopen | 0.21% | 0.22% | 0.053 | 0.064 |

Each day records the position count `n`, observed counts `a`, sums of predicted probabilities `p` and baseline sums `c` in the order above. The headline rates pool all positions. Daily error is mean absolute error in percentage points with equal weight on each day. The time-of-week baseline uses only earlier training observations, grouped by market, local weekday and hour in New York. This is an exploratory comparison.

A reduction includes partial closure, full closure, reversal or liquidation. Adding increases a position in its existing direction. Closing includes reversal. Reopening means closing and entering again within the window, including a direct reversal. Each outcome is counted at most once per observation and outcomes may overlap. The original BWM predicts reductions. Three experimental probability heads use its frozen representation for adding, exiting conditional on reduction and re-entering conditional on exit. Exit and re-entry probabilities are reported unconditionally. The dashboard does not extrapolate these estimates to first-time participants.

## Hourly observations

The live ledger samples up to two recent participants per contract per UTC hour. The one-hour output and an auxiliary two-minute output are evaluated separately. The schedule can be late or miss runs. The live sample and the historical event cohort differ. A zero is an observed negative outcome. Exclusions, unverifiable records and pending outcomes do not count toward probability scores.

Each daily JSON file contains anonymous batch-local rows. The three probabilities in the hour and short vectors refer to the full model, the frequency control and the matched refit in that order. The Brier loss for probability p and binary outcome y equals (p − y)². The separate volume experiment uses its own predictions and outcomes.

New hourly records include `actions` (add, close, reopen). When a position can be verified at maturity, `hourResult.changes` holds the corresponding binary outcomes. Earlier forecasts retain their original fields. Live descriptive patterns use two-sided passive fills, bursts of fills or small infrequent trades. The signals may overlap and cannot verify identity. The hourly sampling process prioritizes recent active traders, so its rates can differ materially from the replay.

Position history uses the smaller group of positions with complete recent history, pooling markets relative to each snapshot. Each of the 37 points reports actions in the preceding hour, spaced five minutes apart. The dashed line leads to one next-hour estimate for the matched positions. The latest start in a batch labels the axis, and the input snapshot precedes that start by ten seconds. A curve is available with at least five eligible observations. The account view includes all issued rows. The 24-hour summary uses only settled outcomes by forecast start. Live minute trade counts use public market candles, independent of the hourly predictions.

The initial December 16 records were transferred from the earlier hosted pilot. The public record excludes account lookups, position side, individual trade times and raw trading histories. Git commits show publication times. The private runner’s seal time records a completed local write before the forecast window began. Public commits can arrive later.

Live data from [Hyperliquid](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint). Historical data derived from [Hydromancer Reservoir](https://docs.hydromancer.xyz/reservoir) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and transformed into aggregate research statistics. This is research on participant behavior. The outcome is a change in what an account holds.


## NVDA example

[Market making](https://vito1820.github.io/bwm-observatory/#trend-maker) · [Systematic](https://vito1820.github.io/bwm-observatory/#trend-auto) · [Low turnover](https://vito1820.github.io/bwm-observatory/#trend-small) · [Aggregate data](loop.json)

This is a separate historical illustration for NVDA on October 19, 2026. At 14:00 UTC, the frozen account model scored 280 distinct eligible holders. At 15:00, 277 of the original accounts still had scorable positions. For each forecast we used only prior trades, up to 2,000 fills per account across the seven markets in the preceding seven days. The oldest timestamp is dropped at the limit. Entry cost and funding were unavailable. A change in the forecast may reflect trades, the passage of time or a change in the eligible set.

Group membership uses profiles from before October 1. The market-making and automation groups use the highest tenth on their respective scores among accounts with at least 100 historical fills. Low turnover uses 10–99 fills with scale and automation scores at or below the medians in that band. Groups can overlap. The total counts distinct accounts once. These trading patterns cannot establish a participant’s identity.

The three style links open separate charts. For the group as of forecast time, every five minutes we count how many of those accounts reduced at least once in the preceding hour. Each series has 49 observations from three hours before the forecast to one hour after it. Index 36 is the forecast time. The dashed segment joins that observation to one estimated endpoint. The 12 later observations only appear as outcomes. We sum individual probabilities for the expected count. At a 50% decision threshold the first hour has 49 hits, 8 false alarms and 13 misses. The second has 41 hits, 12 false alarms and 17 misses. Two hours of replay cannot establish prospective performance.

## Event study

This replay examines 111 previously studied price moves. Selection by predicted probability rounds each group size up. The fraction of observed reductions captured by a selected group is recall. The fraction of selected positions that reduced is precision.

On 127,574 position observations from 11,899 unique accounts, the top 10% per event contained 2,706 of 4,885 actual reductions. With rounding, 12,809 observations were selected. The selected group had a 21.13% reduction rate versus 3.83% overall. A position counts once per event even if it was reduced multiple times.

| Forecast | Individual Brier loss ↓ | Error in group rate, percentage points ↓ |
|---|---:|---:|
| BWM | 0.030620 | 1.346 |
| Training rate | 0.037258 | 2.287 |
| Rate by market | 0.037314 | 2.370 |
| Logistic regression | 0.032852 | 1.502 |
| Default boosted trees | 0.033884 | 1.289 |
| Tuned boosted trees | 0.032360 | 1.267 |
| Refit without learned state | 0.032381 | 1.320 |
| Historical frequency | 0.033784 | 1.759 |

Both tree controls use LightGBM. The default control uses 100 rounds. BWM reduced individual Brier loss by 5.38% against the tuned tree. The tuned tree had a lower point estimate for group error. The paired day-bootstrap 95% interval for that difference included zero. LightGBM was evaluated only on historical data. These results use a retrospectively screened cohort. Each group-rate error is an average across events. Each individual score averages account observations.

The speed statistic measures scoring with previously encoded states on Apple M5, using PyTorch with three CPU threads. After a warm-up, five passes over 127,574 observations yielded 444,850, 576,008, 771,903, 218,014 and 390,237 scores per second. Ingestion, history encoding, prediction storage and settlement are excluded. The deployed sample size is reported separately.

## Behavior explorer

This analysis uses all 8,719,144 matched trades in a separate period covering 70,026 active accounts. We freeze continuous profiles before October 1, 2026 and describe trades on October 18 through November 17 UTC. Each panel takes the highest-scoring tenth among accounts with at least 100 earlier fills and a known score. The reference set includes those accounts. Membership can overlap. The automation score uses short gaps, coverage across hours and repeated sizes. The market-making score uses passive share, balance, activity, market concentration and inventory reversion. The fast-taker index averages the percentile ranks of automation and active fill share. These scores cannot verify who owns or operates an account.

We count each trade once in the two-sided breakdown. An active reversal is an opposite-direction active trade within 15 minutes of the first passive fill for an account, market and UTC quarter hour. We omit liquidation trades, simultaneous split starts and the final 15 minutes without follow-up for this measure. The rapid-repeat metric counts gaps up to two seconds between distinct timestamps across markets. Each rate averages accounts with at least ten relevant observations. This is descriptive evidence of subsequent behavior. It does not establish the accuracy of a model trained on the other cohort.

## Verify the data

Download unfiltered CSVs from the dashboard. The December 16 one-hour digest fixes the first GitHub-issued batch before maturity. The independent volume pilot and its digest are retained in the archive. The checks use Python 3.10 or later.

```sh
python3 reproduce.py
python3 holders.py bwm-paper-events.csv
python3 holders.py bwm-hour-2026-12-16.csv --receipt first_github_hour.json
```

The checks reproduce arithmetic from exported anonymous counts and scores. They cannot reconstruct private account-level trade histories or independently certify runner clocks.
