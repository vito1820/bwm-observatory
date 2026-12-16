# BWM Observatory

[Open the Observatory](https://vito1820.github.io/bwm-observatory/) · [Live forecasts](https://vito1820.github.io/bwm-observatory/#live) · [Anonymous records](data/)

**Will this holder reduce a position in the next hour?** We compare a full Behavioral World Model, a frequency baseline and a matched model trained without learned account state on the same observed positions in seven equity perpetuals. A reduction includes a partial close, full close, reversal or liquidation.

The replay examines 111 previously studied price moves. At each move we select the top fraction by predicted probability, rounding the number of positions up. This descriptive analysis pools repeated observations. The fraction of observed reductions captured by a group is recall. The reduction rate in that group is precision. Neither is a classification accuracy.

The live ledger samples up to two recent participants per contract per UTC hour. The one-hour output and an auxiliary two-minute output are evaluated separately. The schedule can be late or miss runs. The live sample and the historical event cohort differ. A zero is an observed negative outcome. Exclusions, unverifiable records and pending outcomes do not count toward probability scores.

Each daily JSON file contains anonymous batch-local rows. The three probabilities in each vector refer to the full model, the frequency control and the matched refit in that order. The Brier loss for probability p and binary outcome y equals (p − y)². The separate volume experiment uses its own predictions and outcomes.

The initial December 16 records were transferred from the earlier hosted pilot. The public record excludes account lookups, position side, individual trade times and raw trading histories. Git commits show publication times. The private runner’s seal time records a completed local write before the forecast window began. Public commits can arrive later.

Live data from [Hyperliquid](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint). Historical data derived from [Hydromancer Reservoir](https://docs.hydromancer.xyz/reservoir) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and transformed into aggregate research statistics. This is research on participant behavior. It does not forecast stock price direction.
