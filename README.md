# BWM Observatory

[English](https://vito1820.github.io/bwm-observatory/) · [中文](https://vito1820.github.io/bwm-observatory/zh.html) · [Trading styles](https://vito1820.github.io/bwm-observatory/#behaviors) · [Live forecasts](https://vito1820.github.io/bwm-observatory/#live) · [Anonymous records](data/)

**Who will reduce a position in the next hour?** The full Behavioral World Model scores individual positions in seven markets on Hyperliquid xyz. The live chart compares predictions to outcomes. Research exports retain historical frequency and a refit without learned account state as controls. A reduction includes a partial close, full close, reversal or liquidation.

The replay examines 111 previously studied price moves. At each move we select the top fraction by predicted probability, rounding the number of positions up. This descriptive analysis pools repeated observations. The fraction of observed reductions captured by a group is recall. The reduction rate in that group is precision. Neither is a classification accuracy.

The live ledger samples up to two recent participants per contract per UTC hour. The one-hour output and an auxiliary two-minute output are evaluated separately. The schedule can be late or miss runs. The live sample and the historical event cohort differ. A zero is an observed negative outcome. Exclusions, unverifiable records and pending outcomes do not count toward probability scores.

Each daily JSON file contains anonymous batch-local rows. The three probabilities in each vector refer to the full model, the frequency control and the matched refit in that order. The Brier loss for probability p and binary outcome y equals (p − y)². The separate volume experiment uses its own predictions and outcomes.

The initial December 16 records were transferred from the earlier hosted pilot. The public record excludes account lookups, position side, individual trade times and raw trading histories. Git commits show publication times. The private runner’s seal time records a completed local write before the forecast window began. Public commits can arrive later.

Live data from [Hyperliquid](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint). Historical data derived from [Hydromancer Reservoir](https://docs.hydromancer.xyz/reservoir) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and transformed into aggregate research statistics. This is research on participant behavior. The outcome is a change in what an account holds.


## Opening example

[Market making](https://vito1820.github.io/bwm-observatory/#trend-maker) · [Systematic](https://vito1820.github.io/bwm-observatory/#trend-auto) · [Low turnover](https://vito1820.github.io/bwm-observatory/#trend-small) · [Aggregate data](loop.json)

This is a separate historical illustration for NVDA on October 19, 2026. At 14:00 UTC, the frozen account model scored 280 distinct eligible holders. At 15:00, 277 of the original accounts still had scorable positions. For each forecast we used only prior trades, up to 2,000 fills per account across the seven markets in the preceding seven days. The oldest timestamp is dropped at the limit. Entry cost and funding were unavailable. A change in the forecast may reflect trades, the passage of time or a change in the eligible set. The price line is observed. Particle positions are illustrative.

Group membership uses profiles from before October 1. The market-making and automation groups use the highest tenth on their respective scores among accounts with at least 100 historical fills. Low turnover uses 10–99 fills with scale and automation scores at or below the medians in that band. Groups can overlap. The total counts distinct accounts once. These trading patterns cannot establish a participant’s identity.

Each row opens a chart. For the group as of forecast time, every five minutes we count how many of those accounts reduced at least once in the preceding hour. Each series has 49 observations from three hours before the forecast to one hour after it. Index 36 is the forecast time. The dashed segment joins that observation to one estimated endpoint. The 12 later observations only appear as outcomes. We sum individual probabilities for the expected count. At a 50% decision threshold the first hour has 49 hits, 8 false alarms and 13 misses. The second has 41 hits, 12 false alarms and 17 misses. Two hours of replay cannot establish prospective performance.

Live records do not carry the historical profiles. The live chart plots each batch at its last scheduled outcome time, with no line across missing hourly batches. The cohort can change each hour. Unknown outcomes are excluded.

## Replay results and limitations

On 127,574 position observations from 11,899 unique accounts, the top 10% per event contained 2,706 of 4,885 actual reductions. With rounding, 12,809 observations were selected. The selected group had a 21.13% reduction rate versus 3.83% overall. A position counts once per event even if it was reduced multiple times.

| Forecast | Individual Brier loss ↓ | Error in group rate, percentage points ↓ |
|---|---:|---:|
| BWM | 0.030620 | 1.346 |
| LightGBM | 0.032360 | 1.267 |
| Refit without learned state | 0.032381 | 1.320 |
| Historical frequency | 0.033784 | 1.759 |

BWM reduced individual error by 5.38% versus LightGBM. LightGBM had a lower point estimate for group error. The paired day-bootstrap 95% interval for that difference included zero. LightGBM was evaluated only on historical data. These results use a retrospectively screened cohort. Each group-rate error is an average across events. Each individual score averages account observations.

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
