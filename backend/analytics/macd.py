from analytics.moving_averages import calculate_ema


def calculate_macd(
    price_history: list[dict],
    fast_window: int = 12,
    slow_window: int = 26,
    signal_window: int = 9
) -> list[dict]:
    """
    Calculate the Moving Average Convergence Divergence (MACD)

    MACD is the difference between the fast and slow EMAs
    The signal line is an EMA of the MACD values
    The histogram is the difference between the MACD and signal lines

    Returns:
        list[dict]: MACD values, signal values, and histogram
        for each timestamp where all three are available
    """
    if fast_window <= 0 or slow_window <= 0 or signal_window <= 0:
        raise ValueError("Window sizes must be greater than zero.")

    if fast_window >= slow_window:
        raise ValueError("Fast window must be smaller than slow window.")

    # Calculate the fast and slow EMAs
    fast_ema = calculate_ema(price_history, fast_window)
    slow_ema = calculate_ema(price_history, slow_window)

    if not slow_ema:
        return []

    # Match fast and slow EMA values by timestamp
    # Create a dict so we can retrieve the fast EMA for a specific timestamp directly
    # the two lists don't have the same size, fast with a smaller window is longer
    fast_ema_by_timestamp = {
        point["timestamp"]: point["ema"] for point in fast_ema
    }

    macd_values = []

    for point in slow_ema:
        timestamp = point["timestamp"]

        macd_values.append({
            "timestamp": timestamp,
            "macd": fast_ema_by_timestamp[timestamp] - point["ema"]
        })

    # Calculate the signal line using the MACD values
    signal_history = [
        {"timestamp": point["timestamp"], "price_usd": point["macd"]}
        for point in macd_values
    ]

    signal_values = calculate_ema(signal_history, signal_window)

    if not signal_values:
        return []

    # Match MACD and signal values by timestamp
    signal_by_timestamp = {
        point["timestamp"]: point["ema"] for point in signal_values
    }

    results = []

    for point in macd_values:
        timestamp = point["timestamp"]

        if timestamp not in signal_by_timestamp:
            continue

        signal = signal_by_timestamp[timestamp]
        macd = point["macd"]

        results.append({
            "timestamp": timestamp,
            "macd": macd,
            "signal": signal,
            "histogram": macd - signal
        })

    return results
