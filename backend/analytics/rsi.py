
def calculate_rsi(price_history: list[dict], window_size: int) -> list[dict]:
    """
    Calculate the Relative Strength Index (RSI) for prices

    RSI measures the magnitude of recent price gains relative to losses
    """
    if window_size <= 0:
        raise ValueError("Window size must be greater than zero.")

    if len(price_history) <= window_size:
        return []

    # Positive price changes, price increased
    gains = []
    # Negative price changes, price decreased
    losses = []

    # Calculate price changes and separate gains from losses
    for i in range(1, len(price_history)):
        change = (
            price_history[i]["price_usd"]
            - price_history[i - 1]["price_usd"]
        )

        gains.append(max(change, 0))
        losses.append(max(-change, 0))

    # Initialize average gain and loss using the first window_size changes
    average_gain = sum(gains[:window_size]) / window_size
    average_loss = sum(losses[:window_size]) / window_size

    results = []

    # Calculate the first RSI
    if average_loss == 0:
        rsi = 100.0
    else:
        relative_strength = average_gain / average_loss
        rsi = 100 - (100 / (1 + relative_strength))

    results.append({
        "timestamp": price_history[window_size]["timestamp"],
        "rsi": rsi
    })

    # Calculate subsequent RSI values using Wilder's smoothing method
    for i in range(window_size, len(gains)):
        average_gain = (
            average_gain * (window_size - 1) + gains[i]
        ) / window_size

        average_loss = (
            average_loss * (window_size - 1) + losses[i]
        ) / window_size

        if average_loss == 0:
            rsi = 100.0
        else:
            relative_strength = average_gain / average_loss
            rsi = 100 - (100 / (1 + relative_strength))

        results.append({
            "timestamp": price_history[i + 1]["timestamp"],
            "rsi": rsi
        })

    return results
