# Analytics

This module contains Python functions for calculating technical indicators from cryptocurrency price history.

These calculations are deterministic and do not require an LLM.

## Input data

All functions receive `price_history`, a list of dictionaries containing:

```python
[
    {
        "timestamp": 1735689600000,
        "price_usd": 95000.0
    },
    {
        "timestamp": 1735693200000,
        "price_usd": 95200.0
    }
]
```

The examples use hourly price observations, as provided by the market history data source.

## **Indicators**

All functions return a list of dictionaries containing timestamped values. The number of returned values depends on the calculation and its warmup requirements.

| Indicator  | What it measures                                            | Output      |
| ---------- | ----------------------------------------------------------- | ----------- |
| SMA        | Average price over a fixed window                           | Time series |
| EMA        | Weighted average price, giving more weight to recent prices | Time series |
| RSI        | Magnitude of recent gains relative to losses                | Time series |
| MACD       | Difference between fast and slow EMAs, with a signal line   | Time series |
| Volatility | Standard deviation of recent percentage price changes       | Time series |
| Drawdown   | Percentage decline from the highest price reached so far    | Time series |

None of these functions currently returns a single summary value.

### **1. Simple Moving Average (SMA)**

**Function:** `calculate_sma(price_history, window_size)`

SMA calculates the average of the last `window_size` prices at each timestamp.

Each new observation moves the window forward by one price.

**Parameters**

| Parameter       | Description                                     |
| --------------- | ----------------------------------------------- |
| `price_history` | Input price history                             |
| `window_size`   | Number of prices used to calculate each average |

**Warmup**

The first value is available after `window_size` prices.

For example, an SMA with a window size of 24 needs 24 prices before it can calculate its first value.

**Output**

```python
[
    {
        "timestamp": 1735772400000,
        "sma": 95100.0
    },
    {
        "timestamp": 1735776000000,
        "sma": 95200.0
    }
]
```

Each value is associated with the timestamp of the latest price in its calculation window.

### **2. Exponential Moving Average (EMA)**

**Function:** `calculate_ema(price_history, window_size)`

EMA calculates a moving average that gives more weight to recent prices. Unlike SMA, previous EMA values are used in subsequent calculations.

The first EMA is initialized using the SMA of the first `window_size` prices because there is no previous EMA value available yet.

**Parameters**

| Parameter       | Description                                                             |
| --------------- | ----------------------------------------------------------------------- |
| `price_history` | Input price history                                                     |
| `window_size`   | Number of prices used to initialize the EMA and determine its smoothing |

**Warmup**

The first value is available after `window_size` prices.

For example, an EMA with a window size of 26 needs 26 prices to calculate its first value.

**Output**

```python
[
    {
        "timestamp": 1735772400000,
        "ema": 95100.0
    },
    {
        "timestamp": 1735776000000,
        "ema": 95200.0
    }
]
```

Each value is associated with the timestamp of the corresponding price observation.

### **3. Relative Strength Index (RSI)**

**Function:** `calculate_rsi(price_history, window_size)`

RSI measures the magnitude of recent price gains relative to losses. It produces values between 0 and 100.

It first calculates price changes and separates them into gains and losses. The initial average gain and loss are calculated using the first `window_size` changes.

Subsequent values use Wilder's smoothing method.

**Parameters**

| Parameter       | Description                                                          |
| --------------- | -------------------------------------------------------------------- |
| `price_history` | Input price history                                                  |
| `window_size`   | Number of price changes used to initialize the average gain and loss |

**Warmup**

The first value is available after `window_size` price changes, which requires `window_size + 1` prices.

For example, an RSI with a window size of 14 needs 15 prices.

**Output**

```python
[
    {
        "timestamp": 1735740000000,
        "rsi": 62.5
    },
    {
        "timestamp": 1735743600000,
        "rsi": 65.2
    }
]
```

Each value is associated with the timestamp of the latest price used in its calculation.

### **4. Moving Average Convergence Divergence (MACD)**

**Function:** `calculate_macd(price_history, fast_window=12, slow_window=26, signal_window=9)`

MACD measures the difference between a fast EMA and a slow EMA.

It also calculates:

- **MACD line:** Difference between the fast and slow EMAs.
- **Signal line:** EMA of the MACD values.
- **Histogram:** Difference between the MACD line and signal line.

**Parameters**

| Parameter       | Default | Description                    |
| --------------- | ------- | ------------------------------ |
| `price_history` | —       | Input price history            |
| `fast_window`   | 12      | Window size for the fast EMA   |
| `slow_window`   | 26      | Window size for the slow EMA   |
| `signal_window` | 9       | Window size for the signal EMA |

**Warmup**

With the default settings (12, 26, 9):

1. The slow EMA needs 26 prices before the first MACD value is available.
2. The signal EMA needs 9 MACD values before its first value is available.
3. The function returns a result only when the MACD line and signal    line are both available.

Therefore, the first complete MACD result requires 34 prices.

**Output**

```python
[
    {
        "timestamp": 1735808400000,
        "macd": 125.5,
        "signal": 110.2,
        "histogram": 15.3
    },
    {
        "timestamp": 1735812000000,
        "macd": 130.1,
        "signal": 114.8,
        "histogram": 15.3
    }
]
```

### **5. Volatility**

**Function:** `calculate_volatility(price_history, window_size=24)`

Volatility measures how much percentage price changes vary over a given window.

The function first calculates the hourly percentage price changes. It then calculates the sample standard deviation of those changes over a rolling window.

- A higher value indicates that price changes have varied more.
- A lower value indicates that they have been more consistent.

**Parameters**

| Parameter       | Default | Description                                                   |
| --------------- | ------- | ------------------------------------------------------------- |
| `price_history` | —       | Input price history                                           |
| `window_size`   | 24      | Number of hourly percentage changes used for each calculation |

**Warmup**

The first value requires `window_size` percentage changes.

Since each percentage change requires two prices, a window size of 24 needs 25 prices.

The window then advances by one percentage change at each timestamp.

**Output**

```python
[
    {
        "timestamp": 1735772400000,
        "volatility": 0.85
    },
    {
        "timestamp": 1735776000000,
        "volatility": 0.92
    }
]
```

Volatility is expressed in percentage points.

### **6. Drawdown**

**Function:** `calculate_drawdown(price_history)`

Drawdown measures the percentage decline from the highest price reached so far.

Unlike the other indicators, it does not use a fixed rolling window. It tracks the highest price encountered throughout the supplied price history.

When a new highest price is reached, drawdown returns to zero.

**Parameters**

| Parameter       | Description         |
| --------------- | ------------------- |
| `price_history` | Input price history |

**Warmup**

There is no warmup period. A value is calculated for every price observation.

**Output**

```python
[
    {
        "timestamp": 1735689600000,
        "drawdown_pct": 0.0
    },
    {
        "timestamp": 1735693200000,
        "drawdown_pct": -4.5
    },
    {
        "timestamp": 1735696800000,
        "drawdown_pct": -8.0
    },
    {
        "timestamp": 1735700400000,
        "drawdown_pct": 0.0
    }
]
```

The lowest value in the resulting series represents the maximum drawdown over the supplied price history.

## **Validation and empty results**

| Function   | Validation                                                                          | When it returns an empty list                            |
| ---------- | ----------------------------------------------------------------------------------- | -------------------------------------------------------- |
| SMA        | `window_size` must be greater than zero                                             | Not enough prices                                        |
| EMA        | `window_size` must be greater than zero                                             | Not enough prices                                        |
| RSI        | `window_size` must be greater than zero                                             | Not enough prices                                        |
| MACD       | All windows must be greater than zero; fast window must be smaller than slow window | Not enough data to calculate the slow EMA or signal line |
| Volatility | `window_size` must be greater than zero; prices must be positive                    | Not enough prices for a complete window                  |
| Drawdown   | Prices must be positive                                                             | Input history is empty                                   |

SMA, EMA, and RSI do not currently validate that prices are positive.

## Integration with the report workflow

The technical indicators are calculated inside the existing `metrics_node` and added to the `metrics` structure.

The resulting metrics are used in two ways:

1. **Report analysis:** The analyst receives the relevant metric values, rather than the complete time series, to keep its input compact.
2. **Report visualization:** The report builder includes the indicator time series in the final report data, which is saved in PostgreSQL alongside the other report information.

When a saved report is opened, its stored indicator data is retrieved and displayed without recalculating the indicators.

This keeps the calculations deterministic, avoids additional LLM calls, and allows the frontend to display the technical indicators using the saved report data.
