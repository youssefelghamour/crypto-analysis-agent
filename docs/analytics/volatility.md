## Volatility

Volatility measures how much an asset's price fluctuates over time.

We calculate it using the **standard deviation of hourly percentage price changes**.

### What is standard deviation?

Standard deviation measures how spread out a set of values is around their average.

- A low standard deviation means the values tend to stay close to their average.
- A high standard deviation means the values tend to vary more widely.

For example, consider two sets of hourly price changes where each value the price change from one hour to the next:

- Set A: `2%, 3%, 2%, 3%`
- Set B: `-5%, 8%, -3%, 10%`

Set B has much greater variation between its values, so it has a higher standard deviation.

This is useful for measuring volatility because we want to know how much price movements fluctuate, not simply how much the price has increased or decreased.

### Calculation

We calculate volatility using a rolling window of 24 hourly returns.

1. **Calculate hourly returns:** For every two consecutive hourly prices, calculate the percentage change.

   `Return = ((Current Price - Previous Price) / Previous Price) * 100`

2. **Select 24 consecutive returns:** Take the first 24 hourly returns. Calculate their average by adding them together and dividing by 24.

3. **Calculate standard deviation:**

   Standard deviation measures how much the returns differ from their average.

   - **Find the difference:** Subtract the average return from each of the 24 returns. This shows how far each return is above or below the average.
   - **Square the differences:** This makes all differences positive, preventing values above and below the average from cancelling each other out. Larger differences also have a greater impact.
   - **Calculate the average squared difference:** Add all squared differences together and divide by 23 (the number of returns minus one). This gives us the average squared distance from the average return. We subtract one because we use sample standard deviation.
   - **Take the square root:** This brings the result back to the same unit as the original returns: percentage points.

   The final result is the standard deviation of the 24 hourly returns.

4. **Move the window forward:** Store the result with the timestamp of the latest price in the window. Move forward by one return and repeat the calculation using the next 24 returns.

This produces a volatility time series showing how market volatility changes throughout the reporting period.

At least 25 hourly prices are needed to calculate the first value because 24 consecutive returns require 25 prices.

### Implementation details

- Uses hourly historical price observations.
- Calculates percentage returns between consecutive prices.
- Uses a rolling window of 24 returns.
- Uses sample standard deviation (`statistics.stdev`).
- Does not annualize the result.
- Returns an empty list when there are insufficient prices.
