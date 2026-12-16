# BWM Observatory

[English](https://vito1820.github.io/bwm-observatory/) · [中文](https://vito1820.github.io/bwm-observatory/zh.html) · [Behavior explorer](https://vito1820.github.io/bwm-observatory/#behaviors) · [Live forecasts](https://vito1820.github.io/bwm-observatory/#live) · [Anonymous records](data/)

**Will this holder reduce a position in the next hour?** We compare a full Behavioral World Model, a frequency baseline and a matched model trained without learned account state on the same observed positions in seven markets on Hyperliquid xyz. A reduction includes a partial close, full close, reversal or liquidation.

The replay examines 111 previously studied price moves. At each move we select the top fraction by predicted probability, rounding the number of positions up. This descriptive analysis pools repeated observations. The fraction of observed reductions captured by a group is recall. The reduction rate in that group is precision. Neither is a classification accuracy.

The live ledger samples up to two recent participants per contract per UTC hour. The one-hour output and an auxiliary two-minute output are evaluated separately. The schedule can be late or miss runs. The live sample and the historical event cohort differ. A zero is an observed negative outcome. Exclusions, unverifiable records and pending outcomes do not count toward probability scores.

Each daily JSON file contains anonymous batch-local rows. The three probabilities in each vector refer to the full model, the frequency control and the matched refit in that order. The Brier loss for probability p and binary outcome y equals (p − y)². The separate volume experiment uses its own predictions and outcomes.

The initial December 16 records were transferred from the earlier hosted pilot. The public record excludes account lookups, position side, individual trade times and raw trading histories. Git commits show publication times. The private runner’s seal time records a completed local write before the forecast window began. Public commits can arrive later.

Live data from [Hyperliquid](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint). Historical data derived from [Hydromancer Reservoir](https://docs.hydromancer.xyz/reservoir) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and transformed into aggregate research statistics. This is research on participant behavior. The outcome is a change in what an account holds.


## Replay results and limitations

On 127,574 position observations from 11,899 unique accounts, the top 10% per event contained 2,706 of 4,885 actual reductions. With rounding, 12,809 observations were selected. The selected group had a 21.13% reduction rate versus 3.83% overall. A position counts once per event even if it was reduced multiple times. The globe illustrates the 4,885 positive observations. Its coordinates do not encode identities.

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

Download unfiltered CSVs from the dashboard. The December 16 one-hour digest fixes the first GitHub-issued batch before maturity. The volume digest refers to the earlier pilot. The checks use Python 3.10 or later.

```sh
python3 reproduce.py
python3 holders.py bwm-paper-events.csv
python3 holders.py bwm-hour-2026-12-16.csv --receipt first_github_hour.json
python3 verify.py bwm-2026-12-16.csv --receipt launch_20261216.json
```

The checks reproduce arithmetic from exported anonymous counts and scores. They cannot reconstruct private account-level trade histories or independently certify runner clocks.
