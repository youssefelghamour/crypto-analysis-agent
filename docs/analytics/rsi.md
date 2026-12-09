# Relative Strength Index (RSI)

The Relative Strength Index (RSI) is a momentum indicator that measures the magnitude of recent price gains relative to losses. It produces a value between 0 and 100, helping us understand whether an asset has experienced stronger buying or selling pressure over a given period.

RSI uses historical prices to calculate the average gains and losses over a specified `window_size`. Unlike moving averages, it doesn't calculate an average price. Instead, it compares upward and downward price movements.

## 1. How RSI Works

First, we calculate the price change between each consecutive pair of prices.

- If the price increases, the change is recorded as a gain.
- If the price decreases, the change is recorded as a loss.
- If the price stays the same, both gain and loss are zero.

For example, given these prices:

`10, 12, 11, 14, 13`

The price changes are:

`+2, -1, +3, -1`

We separate them into gains and losses:

| Price change | Gain | Loss |
|---:|---:|---:|
| +2 | 2 | 0 |
| -1 | 0 | 1 |
| +3 | 3 | 0 |
| -1 | 0 | 1 |

These values are then used to calculate the average gain and average loss.

## 2. Formula

RSI is calculated in two steps.

First, we calculate the Relative Strength (RS):

$$
RS = \frac{Average\ Gain}{Average\ Loss}
$$

Then we calculate RSI:

$$
RSI = 100 - \frac{100}{1+RS}
$$

The result is always between 0 and 100.

- A higher RSI indicates that gains have been stronger than losses.
- A lower RSI indicates that losses have been stronger than gains.

## 3. Initial Average Gain and Loss

For the first RSI calculation, we use the first `window_size` price changes.

The initial average gain is:

$$
Average\ Gain = \frac{Sum\ of\ Gains}{window\_size}
$$

The initial average loss is:

$$
Average\ Loss = \frac{Sum\ of\ Losses}{window\_size}
$$

For example, with a `window_size` of 3 and price changes of `+2, -1, +3`:

$$
Average\ Gain = \frac{2+0+3}{3} = 1.67
$$

$$
Average\ Loss = \frac{0+1+0}{3} = 0.33
$$

We then calculate RS and RSI using these averages.

The first RSI is available at timestamp 4 because calculating 3 price changes requires 4 prices.

## 4. Updating Average Gain and Loss

After calculating the first RSI, we don't recalculate the average gain and loss from scratch for every new price.

Instead, RSI uses Wilder's smoothing method to update both averages.

The new average gain is:

$$
Average\ Gain_{current} =
\frac{Average\ Gain_{previous}\times(window\_size-1)+Current\ Gain}{window\_size}
$$

The new average loss is:

$$
Average\ Loss_{current} =
\frac{Average\ Loss_{previous}\times(window\_size-1)+Current\ Loss}{window\_size}
$$

These updated averages are then used to calculate the next RSI.

The process continues for every new price, with each updated average becoming the previous average for the next calculation.

## 5. Example: window size = 3

Prices: `10, 12, 11, 14, 13`

The first three price changes are `+2, -1, +3`.

Initial averages:

$$
Average\ Gain = \frac{2+0+3}{3} = 1.67
$$

$$
Average\ Loss = \frac{0+1+0}{3} = 0.33
$$

Initial RSI:

$$
RS = \frac{1.67}{0.33} \approx 5
$$

$$
RSI = 100 - \frac{100}{1+5} \approx 83.33
$$

For the next price change (-1), we update the averages:

$$
Average\ Gain = \frac{1.67\times2+0}{3} \approx 1.11
$$

$$
Average\ Loss = \frac{0.33\times2+1}{3} \approx 0.56
$$

The new RSI is:

$$
RS = \frac{1.11}{0.56} \approx 1.98
$$

$$
RSI = 100 - \frac{100}{1+1.98} \approx 66.44
$$

The results are:

| Timestamp | Price | RSI |
|---|---:|---:|
| 1 | 10 | — |
| 2 | 12 | — |
| 3 | 11 | — |
| 4 | 14 | 83.33 |
| 5 | 13 | 66.44 |

## 6. Interpreting RSI

RSI is commonly interpreted using two reference levels:

- **Above 70:** Often considered overbought, meaning prices have experienced strong upward momentum.
- **Below 30:** Often considered oversold, meaning prices have experienced strong downward momentum.
- **Between 30 and 70:** Neither condition is indicated by these conventional thresholds.

These levels are not guaranteed reversal signals. RSI should be interpreted alongside other market information.

## 7. Input and Output

RSI uses the same historical price input as the moving-average calculations. Each price entry contains:

- `timestamp`: The date and time of the price.
- `price_usd`: The price in USD.

The calculation returns a list containing:

- `timestamp`: The timestamp corresponding to the current price.
- `rsi`: The calculated RSI value.

The first RSI requires `window_size` price changes, meaning at least `window_size + 1` prices are needed.

If the price history is shorter than this, the result is empty.

## 8. Window Sizes in This Project

The `window_size` represents the number of hourly price changes used to calculate RSI.

Our historical price data contains roughly hourly prices. We will use 14 as the default window size, following the conventional RSI period.

For shorter report periods like one day or shorter, `metrics_node` may use a smaller window to ensure enough RSI values are available for analysis and visualization.

The selected window determines how much recent price movement contributes to the RSI calculation.

## 9. Tests

The RSI tests cover:

- Correct RSI calculations.
- Correct timestamps in the returned results.
- Price history shorter than the required window.
- Empty price history.
- Invalid window sizes.
- Periods with no losses.
- Flat price history.

Run the tests from the `backend` directory:

`python -m unittest tests.test_rsi -v`