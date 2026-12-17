import { useState } from "react";
import "./ReportForm.css";
import wingsDown from "./assets/wings-down-transparent.png";


export default function ReportForm({ onClose, onSubmit, pageClass = "" }) {
    const [coin, setCoin] = useState("");
    const [period, setPeriod] = useState("7 days");

    const periods = ["1 day", "7 days", "14 days", "30 days"];

    function handleSubmit(e) {
        e.preventDefault();

        const prompt = `Generate a market report for ${coin} covering the last ${period}.`;
        onSubmit(prompt);
    }

    return (
        <form className={`report-form ${pageClass}`} onSubmit={handleSubmit}>
            <div className="report-form-group">
                <label htmlFor="coin">Cryptocurrency:</label>
                <input
                    id="coin"
                    name="coin"
                    type="text"
                    value={coin}
                    onChange={(e) => setCoin(e.target.value)}
                    placeholder= {
                        pageClass === "reports-page-form"
                        ? "Enter a coin name to generate a new report (e.g. Bitcoin)"
                        : "Search or enter a coin name (e.g. Bitcoin)"}
                    required
                />
            </div>

            <div className="report-form-group">
                <label>Analysis period:</label>

                <div className="report-period-options">
                    {periods.map((option) => (
                        <label key={option}>
                            <input
                                type="radio"
                                name="period"
                                value={option}
                                checked={period === option}
                                onChange={(e) => setPeriod(e.target.value)}
                            />
                            {option}
                        </label>
                    ))}
                </div>
            </div>

            <div className="report-form-actions">
                <button className="report-form-submit" type="submit">
                    Generate report
                    <img className="option-bird" src={wingsDown} alt="" />
                </button>
                <button className="report-form-cancel" type="button" onClick={onClose}>
                    Cancel
                </button>
            </div>
        </form>
    );
}