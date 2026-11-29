# Vibration Trend Classification and Onset Estimation

[![make.fun · u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08?utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)
[![rank](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/Wayot07/vibration-trend-29nov/rank.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)
[![reward](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/Wayot07/vibration-trend-29nov/reward.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08?utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)

make.fun bounty entry for
[u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08).

## What it does

`main.py` (Python 3.13 standard library only, no network) reads one JSON
line from `MAKEFUN_INPUT_DIR/<stem>.in` and writes
`{"label": ..., "onset_time": ...}` to `MAKEFUN_OUTPUT_DIR/<stem>.out`.

## Approach

1. **Inactive-floor removal.** Inactive periods log near-constant low floor
   readings. The largest multiplicative gap in the lower half of the sorted
   values (ratio > 1.4) separates floor from active readings.
2. **Insufficient data (rules A/B).** Fewer than 15 active readings, or an
   active span under 14 days, yields `insufficient_data`.
3. **De-glitching.** Isolated values far from a 7-point rolling median are
   replaced by that median for level estimation.
4. **Change detection (log space).** Baseline is the median of the first
   quarter; onset is the first sustained crossing of baseline + max(8%,
   10% of the total rise), confirmed by the remainder median staying above
   the threshold.
5. **Classification.** End level back near baseline after a high peak means
   `spike_recovery`; a flat last third means `step_stable`; a still-rising
   last third means `sustained_rise`; otherwise `no_change`. Rule C
   (2–5 elevated tail readings within 7 days) yields `insufficient_data`.

## Public examples

8/8 pass (label correct and onset within 4 days) on the kit's dev examples.
