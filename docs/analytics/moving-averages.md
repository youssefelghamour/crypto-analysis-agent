
# Moving Averages: SMA and EMA

Moving averages help us understand price movements by smoothing out short-term price changes. Instead of looking at every price separately, we calculate an average price at each timestamp. This makes it easier to see the general direction of the market.

We use two types of moving averages: Simple Moving Average (SMA) and Exponential Moving Average (EMA). Both use historical prices, but they calculate their averages differently.

## 1. Simple Moving Average (SMA)

SMA calculates the average price at each timestamp using the last `window_size` prices, including the price at the current timestamp.

### Formula

$$
SMA = \frac{P_1 + P_2 + \cdots + P_n}{n}
$$

Where:

- $P_1, P_2, \ldots, P_n$ are the prices inside the current window.
- $n$ is the `window_size`.

For example, with a `window_size` of 3, the SMA at timestamp 3 uses the prices at timestamps 1, 2, and 3.

When we move to timestamp 4, the window moves forward too. It drops the oldest price (10) and includes the newest price (40). The calculation now uses prices 20, 30, and 40.

This keeps happening at every new timestamp, so each timestamp gets its own SMA value based on the prices in its window.

### Example: window size = 3

Prices: `10, 20, 30, 40, 50`

| Timestamp | Price | Prices used | SMA |
|---|---:|---|---:|
| 1 | 10 | — | — |
| 2 | 20 | — | — |
| 3 | 30 | 10, 20, 30 | 20 |
| 4 | 40 | 20, 30, 40 | 30 |
| 5 | 50 | 30, 40, 50 | 40 |

The first two timestamps don't have an SMA because we need 3 prices before we can calculate the first average.

### How it works

The calculation starts at the first timestamp where we have enough prices to fill the window. It takes those prices, calculates their average, and stores the result alongside the timestamp of the last price in that window.

It then moves to the next timestamp, shifts the window forward by one price, and calculates the new average. This continues until we reach the end of the price history.

## 2. Exponential Moving Average (EMA)

**The main difference:** SMA calculates the average of the last `window_size` prices. EMA gives more importance to recent prices.

### Formula

$$
EMA_{current} = (Price_{current} \times \alpha) + (EMA_{previous} \times (1-\alpha))
$$

The smoothing factor is calculated as:

$$
\alpha = \frac{2}{window\_size+1}
$$

The value of `alpha` controls how much importance the current price gets. The remaining weight is given to the previous EMA.

### Example: window size = 3

Prices: `10, 20, 30, 40, 50`

First, we calculate the SMA of the first 3 prices to get the initial EMA:

$$
EMA_3 = \frac{10+20+30}{3} = 20
$$

Since the window size is 3:

$$
\alpha = \frac{2}{3+1} = 0.5
$$

Now we calculate the next EMA using the price at timestamp 4 and the previous EMA:

$$
EMA_4 = (40 \times 0.5) + (20 \times 0.5) = 30
$$

Then we calculate the EMA at timestamp 5 using the new price and the EMA we just calculated:

$$
EMA_5 = (50 \times 0.5) + (30 \times 0.5) = 40
$$

The result is:

| Timestamp | Price | EMA |
|---|---:|---:|
| 1 | 10 | — |
| 2 | 20 | — |
| 3 | 30 | 20 |
| 4 | 40 | 30 |
| 5 | 50 | 40 |

Notice that we don't calculate the average of the last 3 prices again. Instead, we use the previous EMA in every new calculation. This is what makes EMA different from SMA.

### How it works

The calculation starts by using the SMA of the first `window_size` prices to get the first EMA value.

After that, every new EMA uses the current price and the previous EMA. Once the new EMA is calculated, it becomes the previous EMA for the next calculation.

For example, after calculating the EMA at timestamp 4, that value is used when calculating the EMA at timestamp 5. This continues for every new price.

## 3. SMA vs EMA

| | SMA | EMA |
|---|---|---|
| Calculation | Average of the last `window_size` prices | Current price combined with the previous EMA |
| Recent prices | All prices in the window have equal weight | Recent prices have more weight |
| Reaction to price changes | Slower | Faster |
| Previous values | Uses only prices inside the current window | Uses the previous EMA in each new calculation |

## 4. Input and Output

Both calculations use the same input: a list of historical prices ordered from oldest to newest. Each price entry contains:

- `timestamp`: The date and time of the price.
- `price_usd`: The price in USD.

Both calculations return a list containing the timestamp and its moving average:

- SMA results contain `timestamp` and `sma`.
- EMA results contain `timestamp` and `ema`.

Each result uses the timestamp of the last price involved in its calculation. This allows us to align the moving average with the corresponding price when displaying both on the frontend.

The first `window_size - 1` timestamps have no moving average because there aren't enough prices to start the calculation. If the entire price history is shorter than the requested window, the result is empty.

## 5. Window Sizes in This Project

The `window_size` represents the number of prices used in the calculation, not a number of days.

Our historical price data contains roughly hourly prices. Therefore:

| Window size | Approximate time range |
|---:|---|
| 24 | 1 day |
| 72 | 3 days |

These are the initial window sizes we can use for SMA and EMA. They can be adjusted later if we want to display averages over different time ranges.

## 6. Tests

The moving-average tests cover:

- Correct SMA and EMA calculations.
- Correct timestamps in the returned results.
- Price history shorter than the requested window.
- Empty price history.
- Invalid window sizes.

Run the tests from the `backend` directory:

`python -m unittest tests.test_moving_averages -v`
