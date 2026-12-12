from statistics import stdev


def calculate_volatility(
    price_history: list[dict],
    window_size: int = 24,
) -> list[dict]:
    """
    Calculate rolling volatility using the standard deviation
    of hourly percentage price changes

    Returns:
        list[dict]: Volatility values and timestamps for each
        completed rolling window
        list of time series of rolling 24-hour window volatility values,
        with one value for every hour after the first 24 returns are available
    """
    if window_size <= 0:
        raise ValueError("Window size must be greater than zero.")

    if len(price_history) < window_size + 1:
        return []

    returns = []

    for i in range(1, len(price_history)):
        previous_price = price_history[i - 1]["price_usd"]
        current_price = price_history[i]["price_usd"]

        if previous_price <= 0 or current_price <= 0:
            raise ValueError("Prices must be greater than zero.")

        percentage_change = (
            (current_price - previous_price) / previous_price
        ) * 100

        returns.append({
            "timestamp": price_history[i]["timestamp"],
            "return": percentage_change,
        })

    volatility_history = []

    for i in range(window_size, len(returns) + 1):
        window_returns = [
            item["return"] for item in returns[i - window_size:i]
        ]

        volatility_history.append({
            "timestamp": returns[i - 1]["timestamp"],
            "volatility": stdev(window_returns),
        })

    return volatility_history