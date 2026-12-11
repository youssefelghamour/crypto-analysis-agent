## MACD

The Moving Average Convergence Divergence (MACD) is a momentum indicator
that measures the difference between two Exponential Moving Averages.

It consists of three components:

- **MACD line:** Difference between the fast EMA and slow EMA.
- **Signal line:** EMA of the MACD line.
- **Histogram:** Difference between the MACD line and signal line.

### Calculation

We use the conventional MACD parameters:

- Fast EMA: 12
- Slow EMA: 26
- Signal EMA: 9

The calculations are:

MACD = EMA(12) - EMA(26)

Signal = EMA(9) of MACD

Histogram = MACD - Signal

Since our historical prices are hourly, these window sizes represent
hourly observations.

### Warm-up

The slow EMA needs 26 prices before producing its first value.

The signal line needs 9 MACD values before producing its first value.

Therefore, the first complete MACD result is available after 34 prices.

Our implementation returns entries containing all three components:
MACD, signal, and histogram. Initial MACD values without a corresponding
signal value are not included.

### Interpretation

- MACD above signal: positive momentum.
- MACD below signal: negative momentum.
- Positive histogram: MACD is above the signal line.
- Negative histogram: MACD is below the signal line.

The histogram also shows whether the gap between MACD and signal is
widening or narrowing.