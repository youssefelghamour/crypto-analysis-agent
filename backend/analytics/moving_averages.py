
def calculate_sma(price_history: list[dict], window_size: int) -> list[dict]:
    """
    Calculate the Simple Moving Average (SMA) for prices

    At each timestamp, calculate the average of the last window_size
    prices, including the price at the current timestamp
    """
    if window_size <= 0:
        raise ValueError("Window size must be greater than zero.")

    if len(price_history) < window_size:
        return []

    results = []

    # Skip the first (window_size - 1) prices because we can't calculate SMA for them
    for i in range(window_size - 1, len(price_history)):

        # Get the last window_size prices because SMA uses them to calculate the current average
        # +1 includes the current price
        window = price_history[i - window_size + 1:i + 1]

        # SMA = average of these prices at the current timestamp
        average = sum(point["price_usd"] for point in window) / window_size

        results.append({
            "timestamp": price_history[i]["timestamp"],
            "sma": average
        })

    return results


def calculate_ema(price_history: list[dict], window_size: int) -> list[dict]:
    """
    Calculate the Exponential Moving Average (EMA) for prices

    The first EMA is initialized using the SMA of the first window_size
    prices. Each following EMA uses the current price and previous EMA
    """
    if window_size <= 0:
        raise ValueError("Window size must be greater than zero.")

    if len(price_history) < window_size:
        return []

    # Calculate alpha to determine how much weight the current price gets in the EMA
    alpha = 2 / (window_size + 1)

    # Initialize the first EMA using the SMA of the first window_size prices
    # because we cannot apply the EMA formula yet: there is no previous EMA value to use
    previous_ema = sum(
        point["price_usd"] for point in price_history[:window_size]
    ) / window_size

    results = [{
        "timestamp": price_history[window_size - 1]["timestamp"],
        "ema": previous_ema
    }]

    # Skip the first window_size prices because their initial EMA has already been calculated
    for i in range(window_size, len(price_history)):
        current_price = price_history[i]["price_usd"]

        # Calculate the new EMA using the current price and the previous EMA
        current_ema = (
            current_price * alpha
            + previous_ema * (1 - alpha)
        )

        results.append({
            "timestamp": price_history[i]["timestamp"],
            "ema": current_ema
        })

        # Update previous_ema because the next calculation needs the EMA we just calculated
        previous_ema = current_ema

    return results
