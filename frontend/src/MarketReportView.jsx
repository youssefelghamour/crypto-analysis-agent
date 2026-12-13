import "./MarketReportView.css";
import {
    ResponsiveContainer,
    LineChart,
    Line,
    ComposedChart,
    Bar,
    CartesianGrid,
    XAxis,
    YAxis,
    Tooltip,
    ReferenceLine,
    ReferenceArea,
    Legend,
    Cell,
} from "recharts";


/**
 * Merge report time series into a single dataset using timestamps
 */
function mapReportData(report) {
    /**
     * Each indicator has a different starting point due to its warmup period
     * Matching by timestamp allows all charts to share the same data points
     * Missing values are kept as null rather than defaulting to zero
     * Returns an array of objects where each object contains all available values
     * for a single timestamp. This allows all charts to share the same timeline
     * 
     * Example result:
     * [
     *      {
     *          "timestamp": ...,
     *          "price_usd": ...,
     *          "volume_usd": ...,
     *          "sma": ...,
     *          "ema": ...,
     *          "rsi": ...,
     *          "macd": ...,
     *          "signal": ...,
     *          "histogram": ...,
     *          "volatility": ...,
     *          "drawdown_pct": ...
     *      },
     *      ...
     * ]
     */

    // Stores one data object per timestamp as a map as an intermediate structure for merging
    const dataByTimestamp = new Map();

    // Add each observation to the object matching its timestamp
    const addSeries = (series, fields) => {
        series?.forEach((point) => {
            const timestamp = new Date(point.timestamp).getTime();

            // Create a new data object for this timestamp if no other series has used this timestamp yet
            if (!dataByTimestamp.has(timestamp)) {
                // Set timestamp as both the key and the first property of the value object
                dataByTimestamp.set(timestamp, { timestamp });
            }

            const dataPoint = dataByTimestamp.get(timestamp);

            // Add the values from the current observation
            fields.forEach((field) => {
                dataPoint[field] = point[field] ?? null;
            });
        });
    };

    addSeries(report.price_history, ["price_usd"]);
    addSeries(report.volume_history, ["volume_usd"]);
    addSeries(report.metrics.sma, ["sma"]);
    addSeries(report.metrics.ema, ["ema"]);
    addSeries(report.metrics.rsi, ["rsi"]);
    addSeries(report.metrics.macd, ["macd", "signal", "histogram"]);
    addSeries(report.metrics.volatility, ["volatility"]);
    addSeries(report.metrics.drawdown, ["drawdown_pct"]);

    // Convert the combined data map into an array, ordered by timestamp
    return Array.from(dataByTimestamp.values()).sort(
        (a, b) => a.timestamp - b.timestamp
    );
}


function formatDate(value) {
    return new Date(value).toLocaleDateString("en-US", {
        month: "short",
        day: "numeric",
    });
}

function formatPrice(value) {
    return `$${value.toLocaleString("en-US", {
        maximumFractionDigits: value >= 1000 ? 0 : value >= 1 ? 2 : 6,
    })}`;
}

function formatCompact(value) {
    return formatCurrency(value);
}

function formatCurrency(value) {
    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
        notation: "compact",
        maximumFractionDigits: 2,
    }).format(value);
}

function formatPercent(value) {
    return `${value > 0 ? "+" : ""}${value.toFixed(2)}%`;
}


/**
 * Display all available indicator values for the hovered timestamp
 *
 * The tooltip uses the complete merged data point, not just the series
 * displayed in the chart currently being hovered
 */
function SharedTooltip({ active, payload }) {
    if (!active || !payload?.length) {
        return null;
    }

    const point = payload[0].payload;

    const items = [
        { label: "Price", color: "#44688f", value: point.price_usd, format: formatPrice },
        { label: "Volume", color: "#94a3b8", value: point.volume_usd, format: formatCompact },
        { label: "SMA", color: "#94a3bd", value: point.sma, format: formatPrice },
        { label: "EMA", color: "#239a8c", value: point.ema, format: formatPrice },
        { label: "RSI", color: "#8a70bd", value: point.rsi, format: (value) => value.toFixed(2) },
        { label: "MACD", color: "#44688f", value: point.macd, format: (value) => value.toFixed(2) },
        { label: "Signal", color: "#c9913f", value: point.signal, format: (value) => value.toFixed(2) },
        { label: "Histogram", color: "#94a3b8", value: point.histogram, format: (value) => value.toFixed(2) },
        { label: "Volatility", color: "#4f93b8", value: point.volatility, format: (value) => `${value.toFixed(2)}%` },
        { label: "Drawdown", color: "#c26b75", value: point.drawdown_pct, format: formatPercent },
    ];

    return (
        <div className="recharts-default-tooltip">
            <p className="report-tooltip-date">
                {new Date(point.timestamp).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" })}
            </p>

            {items.map((item) => (
                <div className="report-tooltip-row" key={item.label}>
                    <span>
                        <i style={{ background: item.color }} />
                        {item.label}
                    </span>
                    <strong>
                        {item.value == null ? "—" : item.format(item.value)}
                    </strong>
                </div>
            ))}
        </div>
    );
}


function MarketReportView({ report }) {
    const { metrics, analysis } = report;
    const chartData = mapReportData(report);

    // Most recent non-missing value of a series
    const latest = (key) => chartData.findLast((point) => point[key] != null)?.[key];

    const tone = (value) => (value > 0 ? "up" : value < 0 ? "down" : "neutral");

    // Compare two values and describe the first relative to the second
    const compare = (label, a, b) => {
        if (a == null || b == null) return { label, state: "—", tone: "neutral" };
        return { label, state: a > b ? "Above" : a < b ? "Below" : "Equal", tone: tone(a - b) };
    };

    const rsi = latest("rsi");
    const signals = [
        compare("Price vs SMA", latest("price_usd"), latest("sma")),
        compare("Price vs EMA", latest("price_usd"), latest("ema")),
        compare("MACD vs Signal", latest("macd"), latest("signal")),
        {
            label: "RSI",
            state: rsi == null ? "—" : rsi >= 70 ? "Overbought" : rsi <= 30 ? "Oversold" : "Neutral",
            tone: rsi >= 70 || rsi <= 30 ? "warn" : "neutral",
        },
    ];

    const indicators = [
        {
            label: "Current price",
            value: formatCurrency(metrics.current_price_usd),
        },
        {
            label: "Market cap",
            value: formatCurrency(metrics.market_cap_usd),
        },
        {
            label: "24h change",
            value: formatPercent(metrics.price_change_24h_pct),
            tone: tone(metrics.price_change_24h_pct),
        },
        {
            label: "Period change",
            value: formatPercent(metrics.period_change_pct),
            tone: tone(metrics.period_change_pct),
        },
        {
            label: "24h volume",
            value: formatCurrency(metrics.total_volume_24h_usd),
        },
        {
            label: "Volatility",
            value: `${metrics.price_volatility_pct.toFixed(2)}%`,
        },
    ];

    const chartMargin = { top: 2, right: 0, left: 0, bottom: 2 };

    const crosshair = { stroke: "#64748b", strokeDasharray: "4 4" };

    const sharedLegend = (
        <Legend verticalAlign="top" align="left" iconType="plainline" />
    );

    const sharedXAxis = (
        <XAxis
            dataKey="timestamp"
            type="number"
            scale="time"
            orientation="top"
            padding={{ left: 6, right: 6 }}
            domain={["dataMin", "dataMax"]}
            tickFormatter={formatDate}
            minTickGap={35}
        />
    );

    // Same time scale as sharedXAxis, without reserving space for labels
    const hiddenXAxis = <XAxis {...sharedXAxis.props} hide />;

    const sharedGrid = (
        <CartesianGrid stroke="#edf0f3" />
    );

    return (
        <div className="market-report">
            <div className="report-header">
                <div>
                    <h2>{report.coin_name} Market Report</h2>
                    <span>
                        {report.coin_symbol} · {report.period_days}-day analysis
                    </span>
                </div>

                <span className={`confidence confidence-${analysis.confidence?.toLowerCase()}`}>
                    {analysis.confidence} Confidence
                </span>
            </div>

            <section className="report-section">
                <h3>Summary</h3>
                <p className="report-analysis-text">{analysis.summary}</p>
            </section>

            <section className="report-section">
                <h3>Market indicators</h3>
                <div className="report-metrics">
                    {indicators.map((item) => (
                        <div className="report-metric" key={item.label}>
                            <span>{item.label}</span>
                            <strong>{item.value}</strong>
                        </div>
                    ))}
                </div>
            </section>

            <h3 className="report-charts-title">Technical analysis</h3>

            <div className="report-ticker">
                <div className="ticker">
                    <h4>{report.coin_symbol}</h4>
                    <strong>{formatPrice(metrics.current_price_usd)}</strong>
                    <b className={tone(metrics.price_change_24h_pct)}>
                        {formatPercent(metrics.price_change_24h_pct)} 24h
                    </b>
                </div>

                <span>
                    {report.coin_name} · {report.period_days}-day analysis · Data as of{" "}
                    {new Date(report.generated_at).toLocaleString(undefined, { timeZoneName: "short" })}
                </span>
            </div>

            <div className="report-grid">
                <aside className="report-sidebar">
                    <section className="report-section">
                        <h3>Market indicators</h3>
                        <div className="report-metrics">
                            {indicators.map((item) => (
                                <div className="report-metric" key={item.label}>
                                    <span>{item.label}</span>
                                    <strong className={item.tone}>{item.value}</strong>
                                </div>
                            ))}
                        </div>
                    </section>

                    <section className="report-section">
                        <h3>Signals</h3>
                        <div className="report-metrics">
                            {signals.map((item) => (
                                <div className="report-metric" key={item.label}>
                                    <span>{item.label}</span>
                                    <strong className={item.tone}>{item.state}</strong>
                                </div>
                            ))}
                        </div>
                    </section>
                </aside>

            <div className="technical-chart-panel">
                {/* Price History + Moving Averages */}
                <section className="report-section">
                    <h3>Price History</h3>

                    <div className="report-chart">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart
                                data={chartData}
                                syncId="market-charts"
                                margin={chartMargin}
                            >
                                {sharedGrid}
                                {sharedXAxis}
                                {sharedLegend}

                                <YAxis orientation="right"
                                    domain={["auto", "auto"]}
                                    tickFormatter={formatPrice}
                                    width={60}
                                />

                                <Tooltip content={<SharedTooltip />} cursor={crosshair} filterNull={false} />

                                <Line
                                    type="linear"
                                    dataKey="price_usd"
                                    name="Price"
                                    stroke="#44688f"
                                    strokeWidth={1.8}
                                    dot={false}
                                />

                                <Line
                                    type="linear"
                                    dataKey="sma"
                                    name="SMA"
                                    stroke="#94a3bd"
                                    strokeWidth={1.8}
                                    dot={false}
                                />

                                <Line
                                    type="linear"
                                    dataKey="ema"
                                    name="EMA"
                                    stroke="#239a8c"
                                    strokeWidth={1.8}
                                    dot={false}
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </section>

                {/* Trading Volume */}
                <section className="report-section">
                    <h3>Trading Volume</h3>

                    <div className="report-chart">
                        <ResponsiveContainer width="100%" height="100%">
                            <ComposedChart
                                data={chartData}
                                syncId="market-charts"
                                margin={chartMargin}
                            >
                                {sharedGrid}
                                {hiddenXAxis}
                                {sharedLegend}

                                <YAxis orientation="right" tickFormatter={formatCompact} width={60} />

                                <Tooltip content={<SharedTooltip />} cursor={crosshair} filterNull={false} />

                                <Bar dataKey="volume_usd" name="Volume" fill="#94a3b8">
                                    {chartData.map((point, index) => (
                                        <Cell
                                            key={point.timestamp}
                                            fill={point.price_usd < chartData[index - 1]?.price_usd ? "#cc5f65" : "#2f9275"}
                                        />
                                    ))}
                                </Bar>
                            </ComposedChart>
                        </ResponsiveContainer>
                    </div>
                </section>

                {/* RSI */}
                <section className="report-section">
                    <h3>Relative Strength Index (RSI)</h3>

                    <div className="report-chart">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart
                                data={chartData}
                                syncId="market-charts"
                                margin={chartMargin}
                            >
                                {sharedGrid}
                                {hiddenXAxis}
                                {sharedLegend}

                                <YAxis orientation="right" domain={[0, 100]} ticks={[0, 30, 50, 70, 100]} width={60} />

                                <Tooltip content={<SharedTooltip />} cursor={crosshair} filterNull={false} />

                                <ReferenceArea y1={70} y2={100} fill="#cc5f65" fillOpacity={0.08} />
                                <ReferenceArea y1={0} y2={30} fill="#2f9275" fillOpacity={0.08} />

                                <ReferenceLine
                                    y={70}
                                    stroke="#cc5f65"
                                    strokeDasharray="4 4"
                                />

                                <ReferenceLine
                                    y={30}
                                    stroke="#2f9275"
                                    strokeDasharray="4 4"
                                />

                                <Line
                                    type="linear"
                                    dataKey="rsi"
                                    name="RSI"
                                    stroke="#8a70bd"
                                    strokeWidth={1.8}
                                    dot={false}
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </section>

                {/* MACD */}
                <section className="report-section">
                    <h3>MACD</h3>

                    <div className="report-chart">
                        <ResponsiveContainer width="100%" height="100%">
                            <ComposedChart
                                data={chartData}
                                syncId="market-charts"
                                margin={chartMargin}
                            >
                                {sharedGrid}
                                {hiddenXAxis}
                                {sharedLegend}

                                <YAxis orientation="right" width={60} />

                                <Tooltip content={<SharedTooltip />} cursor={crosshair} filterNull={false} />

                                <ReferenceLine y={0} stroke="#888" />

                                <Bar
                                    dataKey="histogram"
                                    name="Histogram"
                                    fill="#94a3b8"
                                >
                                    {chartData.map((point) => (
                                        <Cell
                                            key={point.timestamp}
                                            fill={point.histogram < 0 ? "#cc5f65" : "#2f9275"}
                                        />
                                    ))}
                                </Bar>

                                <Line
                                    type="linear"
                                    dataKey="macd"
                                    name="MACD"
                                    stroke="#44688f"
                                    strokeWidth={1.8}
                                    dot={false}
                                />

                                <Line
                                    type="linear"
                                    dataKey="signal"
                                    name="Signal"
                                    stroke="#c9913f"
                                    strokeWidth={1.8}
                                    dot={false}
                                />
                            </ComposedChart>
                        </ResponsiveContainer>
                    </div>
                </section>

                {/* Volatility */}
                <section className="report-section">
                    <h3>Volatility</h3>

                    <div className="report-chart">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart
                                data={chartData}
                                syncId="market-charts"
                                margin={chartMargin}
                            >
                                {sharedGrid}
                                {hiddenXAxis}
                                {sharedLegend}

                                <YAxis orientation="right"
                                    tickFormatter={(value) => `${value.toFixed(1)}%`}
                                    width={60}
                                />

                                <Tooltip content={<SharedTooltip />} cursor={crosshair} filterNull={false} />

                                <Line
                                    type="linear"
                                    dataKey="volatility"
                                    name="Volatility"
                                    stroke="#4f93b8"
                                    strokeWidth={1.8}
                                    dot={false}
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </section>

                {/* Drawdown */}
                <section className="report-section">
                <h3>Drawdown</h3>

                <div className="report-chart">
                    <ResponsiveContainer width="100%" height="100%">
                        <LineChart
                            data={chartData}
                            syncId="market-charts"
                            margin={chartMargin}
                        >
                            {sharedGrid}
                            {hiddenXAxis}

                            <YAxis orientation="right"
                                tickFormatter={formatPercent}
                                width={60}
                            />

                            <Tooltip content={<SharedTooltip />} cursor={crosshair} filterNull={false} />

                            <ReferenceLine y={0} stroke="#888" />

                            <Line
                                type="linear"
                                dataKey="drawdown_pct"
                                name="Drawdown"
                                stroke="#c26b75"
                                strokeWidth={1.8}
                                dot={false}
                            />
                        </LineChart>
                    </ResponsiveContainer>
                </div>

                <div className="drawdown-label">
                    <i />
                    Drawdown {latest("drawdown_pct") != null && formatPercent(latest("drawdown_pct"))}
                </div>
            
                </section>

            </div>
            </div>

            <section className="report-section">
                <h3>Key findings</h3>
                <ul className="report-findings-list">
                    {analysis.key_findings.map((finding, index) => (
                        <li key={index}>{finding}</li>
                    ))}
                </ul>
            </section>

            <section className="report-section">
                <h3>Risks</h3>
                <ul className="report-findings-list">
                    {analysis.risks.map((risk, index) => (
                        <li key={index}>{risk}</li>
                    ))}
                </ul>
            </section>

            <section className="report-section">
                <h3>Market outlook</h3>
                <p className="report-analysis-text">{analysis.outlook}</p>
            </section>

            <section className="report-section">
                <h3>Confidence assessment</h3>
                <div className="confidence-badge">
                    <span className={`confidence confidence-${analysis.confidence?.toLowerCase()}`}>
                        {analysis.confidence} Confidence
                    </span>
                </div>
                <p className="report-analysis-text">{analysis.confidence_reason}</p>
            </section>

            <section className="report-section">
                <h3>Related News</h3>

                <div className="report-news">
                    {report.news.map((article) => (
                        <a
                            className="report-news-card"
                            href={article.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            key={article.url}
                        >
                            <div className="report-news-meta">
                                <span>{article.source}</span>
                                <span>{formatDate(article.published_at)}</span>
                            </div>

                            <h4>{article.title}</h4>
                        </a>
                    ))}
                </div>
            </section>

            <div className="report-footer">
                <span>
                    Generated {new Date(report.generated_at).toLocaleString()}
                </span>
                <span>
                    <b>Market data:</b> {report.data_sources.join(", ")},{" "}
                    <b>News provider:</b> {report.news_provider || "GDELT"}
                </span>
            </div>
        </div>
    );
}

export default MarketReportView;