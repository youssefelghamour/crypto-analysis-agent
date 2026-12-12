def calculate_drawdown(price_history: list[dict]) -> list[dict]:
    """
    Calculate the percentage drawdown from the highest price reached so far

    Returns:
        list[dict]: Drawdown percentages and timestamps for each price observation
    """
    drawdown_history = []
    highest_price = None

    for item in price_history:
        current_price = item["price_usd"]

        if current_price <= 0:
            raise ValueError("Prices must be greater than zero.")

        if highest_price is None or current_price > highest_price:
            highest_price = current_price

        drawdown_pct = (
            (current_price - highest_price) / highest_price
        ) * 100

        drawdown_history.append({
            "timestamp": item["timestamp"],
            "drawdown_pct": drawdown_pct,
        })

    return drawdown_history