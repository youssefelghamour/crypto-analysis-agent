## Drawdown

Drawdown measures how far an asset's price has fallen from its highest price reached so far.

Unlike hourly percentage returns, drawdown measures the decline from a previous peak rather than from the previous price.

### Calculation

We calculate drawdown for every price observation.

1. **Track the highest price:** Start with the first price and keep track of the highest price reached so far.
2. **Compare the current price:** For each new observation, compare its price with the highest price recorded so far.
3. **Calculate the percentage decline:** Subtract the highest price from the current price, divide by the highest price, and multiply by 100.

`Drawdown = ((Current Price - Previous Peak) / Previous Peak) * 100`

4. **Update the peak:** If the current price exceeds the previous peak, it becomes the new peak and drawdown resets to 0%.

This produces a drawdown time series showing how far the price is below its previous peaks throughout the reporting period.

### Interpretation

- 0% means the price is at a new peak or has reached its previous peak.
- A negative drawdown means the price is below its previous peak.
- A larger negative value indicates a deeper decline.

**Maximum drawdown** is the largest peak-to-trough decline during the reporting period. It can be obtained by taking the lowest value in the drawdown time series.

### Implementation details

- Uses hourly historical price observations.
- Tracks the highest price reached so far.
- Calculates drawdown as a percentage for every timestamp.
- Returns a time series containing timestamps and drawdown percentages.
- Does not require a rolling window.