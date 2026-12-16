import { useEffect, useState } from "react";
import MarketReportView from "./MarketReportView";
import "./MarketReportView.css";
import "./ReportsPage.css";
import ReportForm from "./ReportForm";


const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";


export default function ReportsPage({ userId, handleReportSubmit }) {
    const [reports, setReports] = useState([]);
    const [selectedReport, setSelectedReport] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function fetchReports() {
            try {
                const response = await fetch(
                    `${API_URL}/reports?user_id=${encodeURIComponent(userId)}`
                );

                if (!response.ok) {
                    throw new Error("Failed to load reports.");
                }

                setReports(await response.json());
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        fetchReports();
    }, [userId]);

    async function openReport(reportId) {
        setLoading(true);
        setError("");

        try {
            const response = await fetch(
                `${API_URL}/reports/${reportId}?user_id=${encodeURIComponent(userId)}`
            );

            if (!response.ok) {
                throw new Error("Failed to load report.");
            }

            setSelectedReport(await response.json());
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    if (loading) {
        return <section className="reports-page">Loading...</section>;
    }

    if (error) {
        return <section className="reports-page">{error}</section>;
    }

    if (selectedReport) {
        return (
            <section className="reports-page">
                <button
                    className="primary-button"
                    onClick={() => setSelectedReport(null)}
                >
                    ← Back to reports
                </button>

                <div className="report-detail-header">
                    {/*<h2>{selectedReport.title}</h2>*/}
                    <span>{new Date(selectedReport.created_at).toLocaleDateString()}</span>
                </div>

                <MarketReportView report={selectedReport.report_data} />
            </section>
        );
    }

    return (
        <section className="reports-page">
            <div className="reports-header">
                <div>
                    <span className="eyebrow">YOUR RESEARCH</span>
                    <h2>Previous reports</h2>
                    <p>Your previously generated market reports.</p>
                </div>
                <span>{reports.length} reports</span>
            </div>

            <div className="reports-create">
                <ReportForm
                    pageClass="reports-page-form"
                    onSubmit={handleReportSubmit}
                />
            </div>

            <div className="reports-section">
                {reports.length === 0 ? (
                    <p>No reports generated yet.</p>
                ) : (
                    <div className="reports-list">
                        {reports.map((report) => (
                            <button
                                key={report.id}
                                className="report-card"
                                onClick={() => openReport(report.id)}
                            >
                                <strong>{report.title}</strong>
                                <p>{report.prompt.slice(0, 60)}{report.prompt.length > 50 ? "..." : ""}</p>
                                <span className="report-card-date">
                                    {new Date(report.created_at).toLocaleDateString()}
                                </span>
                            </button>
                        ))}
                    </div>
                )}
            </div>
        </section>
    );
}
