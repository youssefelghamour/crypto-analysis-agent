import { useCallback, useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";
import MarketTicker from "./MarketTicker";
import MarketWatch from "./MarketWatch";
import MarketPerformance from "./MarketPerformance";
import MarketReportView from "./MarketReportView";
import ReportsPage from "./ReportsPage";
import ReportForm from "./ReportForm";
import {
  LayoutDashboard,
  ChartNoAxesCombined,
  FileText,
  MessageCircle,
  Bitcoin,
  ArrowUpRight
} from "lucide-react";
import wingsUp from "./assets/wings-up-transparent.png";
import wingsDown from "./assets/wings-down-transparent.png";
import drongoGif from "./assets/flying-drongo-gif.gif";


const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";


/**
 * Get the thread_id from the URL in case of a refresh: /conversation/thread_id
 * Or from localstorage if it exists
 */
function getInitialThreadId() {
  const match = window.location.pathname.match(/^\/conversations\/([^/]+)$/);

  return match
    ? decodeURIComponent(match[1])
    : localStorage.getItem("crypto-agent-thread-id") || null;
}

function normalizeMarkdown(content) {
  // Sometimes the LLM returns escaped markdown with backslashes
  // This function removes any backlash that comes before * _ ~ | used to skip them (\* to *)
  return content.replace(/\\([*_~|])/g, "$1");
}

function formatPrice(value) {
    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
        notation: "compact",
        maximumFractionDigits: 2,
    }).format(value);
}


function App() {
  const [userId] = useState(() => {
    // Get user id from localstorage if it exists
    let id = localStorage.getItem("crypto-agent-user-id");

    // Otherwise create a new one and store it
    if (!id) {
      id = crypto.randomUUID();
      localStorage.setItem("crypto-agent-user-id", id);
    }

    return id;
  });
  // Only needed on refresh and startup to restore the last conversation
  // Used in useEffect and seperated from ThreadId so when the threadId changes from
  // an agent response, we don't reload the conversation with a request to the backend
  const [initialThreadId] = useState(getInitialThreadId);
  const [threadId, setThreadId] = useState(initialThreadId);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [activePage, setActivePage] = useState(() => {
    // Controls which page is displayed: overview (main page), discussion, report and analysis
    // Stay on a discussion page on refresh, otherwise display active page from localstorage or overview
    return window.location.pathname.startsWith("/conversations/")
      ? "discussion"
      : localStorage.getItem("crypto-agent-active-page") || "overview";
  });
  const [globalStats, setGlobalStats] = useState(null);
  const [conversations, setConversations] = useState([]);
  const [showReportForm, setShowReportForm] = useState(false);


  /** Saves threadId to localStorage whenever it changes in state */
  useEffect(() => {
    if (threadId) {
      localStorage.setItem("crypto-agent-thread-id", threadId);
    } else {
      localStorage.removeItem("crypto-agent-thread-id");
    }
  }, [threadId]);

  /** Restore the conversation messages from the backend after a page refresh
   * We use initialThreadId so this only loads the conversation that existed
   * when the app opened, not every time threadId changes
   */
  useEffect(() => {
    if (!initialThreadId) return;

    async function loadConversation() {
      const response = await fetch(
        `${API_URL}/conversations/${encodeURIComponent(initialThreadId)}?user_id=${encodeURIComponent(userId)}`
      );

      if (!response.ok) {
        throw new Error(`Failed to load conversation: ${response.status}`);
      }

      const data = await response.json();
      setMessages(data.messages);
    }

    loadConversation().catch(console.error);
  }, [initialThreadId, userId]);

  /** Saves active page to localstorage whenever it changes in state */
  useEffect(() => {
    localStorage.setItem("crypto-agent-active-page", activePage);
  }, [activePage]);

  /** Fetch the user's conversations for the history in the sidebar */
  useEffect(() => {
    loadConversations().catch(console.error);
  }, [userId]);

  /** Handle browser back and forward navigation
   * Load the conversation matching the URL, or clear the chat if no ID exists
   */
  useEffect(() => {
    function handlePopState() {
      const match = window.location.pathname.match(
        /^\/conversations\/([^/]+)$/
      );

      if (match) {
        // Restore the conversation without creating another history entry
        openConversation(decodeURIComponent(match[1]), false);
      } else {
        // No conversation ID in the URL: show a fresh discussion
        setThreadId(null);
        setMessages([]);
        setActivePage("discussion");
      }
    }

    window.addEventListener("popstate", handlePopState);

    return () => {
      window.removeEventListener("popstate", handlePopState);
    };
  }, [openConversation]);

  /** Fetches Global Stats from the backend and update stats every 5 min */
  useEffect(() => {
    let active = true;

    async function fetchGlobalStats() {
      try {
        const response = await fetch(`${API_URL}/market/global`);

        if (!response.ok) {
          throw new Error("Failed to fetch global market data");
        }

        const data = await response.json();

        if (active) {
          setGlobalStats(data);
        }
      } catch (error) {
        console.error("Global market data error:", error);
      }
    }

    fetchGlobalStats();

    const interval = setInterval(fetchGlobalStats, 300_000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);


  /** Fetch the user's conversations to update the sidebar history
   * with the newly created conversation
   */
  async function loadConversations() {
    const response = await fetch(
      `${API_URL}/conversations?user_id=${encodeURIComponent(userId)}`
    );

    if (!response.ok) {
      throw new Error(`Failed to load conversations: ${response.status}`);
    }

    const data = await response.json();
    setConversations(data);
  }

  async function sendMessage(event, prompt = null) {
    event?.preventDefault();

    // Flag to check if we're creating a new cnoversation
    const isNewConversation = !threadId;

    // Get the message from the report form or the input field
    const message = (prompt ?? input).trim();
    if (!message || loading) return;

    setInput("");
    // Adds the user message to the UI
    setMessages((current) => [...current, { role: "user", content: message }]);
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/agent`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: userId,
          message,
          // makes sure report submissions start a new conversation rather than accidentally
          // using the previous threadId because startNewChat() may not have updated threadId yet
          thread_id: prompt ? null : threadId,
        }),
      });

      if (!response.ok) {
        throw new Error(`API request failed: ${response.status}`);
      }

      const data = await response.json();

      // Adds the assistant response with its intent
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: data.response,
          intent: data.intent,
        },
      ]);

      // Save the threadID in state
      setThreadId(data.thread_id);

      if (isNewConversation) {
        // Refresh sidebar history only after a new conversation is added
        await loadConversations();

        // Update the URL with the new conversation threadId
        window.history.pushState(
          {},
          "",
          `/conversations/${encodeURIComponent(data.thread_id)}`
        );
      }
    } catch (error) {
      setMessages((current) => [
        ...current,
        { role: "error", content: error.message || "Something went wrong." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  /** Start a new conversation. Backend will genereate its threadId when the first msg is sent */
  function startNewChat() {
    if (loading) return;
    setThreadId(null);
    setMessages([]);
    setActivePage("discussion");

    // Remove the conversation threadId from the URL
    window.history.pushState({}, "", "/");
  }

  /** Switch to an existing cliked-on conversation and fetche its messages
   * updateUrl: flag that controls whether the function changes the browser URL
   *    - User clicks a conversation: We fetch its messages AND update the URL
   *    - User clicks Back/Forward: The browser has already changed the URL, we only fetch the messages
   */
  async function openConversation(selectedThreadId, updateUrl = true) {
    if (loading) return;

    try {
      const response = await fetch(
        `${API_URL}/conversations/${encodeURIComponent(selectedThreadId)}?user_id=${encodeURIComponent(userId)}`
      );

      if (!response.ok) {
        throw new Error(`Failed to load conversation: ${response.status}`);
      }

      const data = await response.json();

      setThreadId(data.thread_id);
      setMessages(data.messages);
      setActivePage("discussion");

      // Update the URL to match the selected conversation only when the user manually selects a conversation
      if (updateUrl) {
        window.history.pushState(
          {},
          "",
          `/conversations/${encodeURIComponent(data.thread_id)}`
        );
      }
    } catch (error) {
      console.error(error);
    }
  }

  /** Update the URL and activePage for the current page */
  function navigateToPage(page) {
    setActivePage(page);

    const paths = {
      overview: "/",
      analysis: "/analysis",
      reports: "/reports",
      discussion: "/discussion",
    };

    window.history.pushState({}, "", paths[page]);
  }

  async function handleReportSubmit(prompt) {
    startNewChat();
    sendMessage(null, prompt);
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <img src="/src/assets/logo.jpeg" alt="RECON" />
          </div>
          <div>
            <strong>Recon</strong>
            <span></span>
          </div>
        </div>

        <span className="nav-label">WORKSPACE</span>

        <nav className="navigation">
          <button
            className={activePage === "overview" ? "nav-item active" : "nav-item"}
            onClick={() => navigateToPage("overview")}
          >
            <LayoutDashboard size={18} />
            Overview
          </button>

          <button
            className={activePage === "analysis" ? "nav-item active" : "nav-item"}
            onClick={() => navigateToPage("analysis")}
          >
            <ChartNoAxesCombined size={18} />
            Market analysis
          </button>

          <button
            className={activePage === "reports" ? "nav-item active" : "nav-item"}
            onClick={() => navigateToPage("reports")}
          >
            <FileText size={18} />
            Reports
          </button>

          <button
            className={activePage === "discussion" ? "nav-item active" : "nav-item"}
            onClick={() => navigateToPage("discussion")}
          >
            <MessageCircle size={18} />
            Discussion
          </button>
        </nav>

        <div className="conversation-history">
          <span className="nav-label">RECENT DISCUSSIONS</span>

          {conversations.map((conversation) => (
            <button
              key={conversation.thread_id}
              className={`conversation-item ${(threadId === conversation.thread_id && activePage === "discussion") ? "active" : ""}`}
              onClick={() => openConversation(conversation.thread_id)}
            >
              {conversation.title || "New discussion"}
            </button>
          ))}
        </div>

        <div className="sidebar-bottom">
          <button className="new-chat-button" onClick={startNewChat}>
            + New discussion
          </button>
          <div className="sidebar-footer">
            <span className="status-dot" />
            AI research assistant
          </div>
        </div>
      </aside>

      <main className="main">
        <MarketTicker />
        <header className="topbar">
          <div>
            <span className="breadcrumb">WORKSPACE / {activePage.toUpperCase()}</span>
            <h1>
              {activePage === "overview" && "Market overview"}
              {activePage === "analysis" && "Market analysis"}
              {activePage === "reports" && "Research reports"}
              {activePage === "discussion" && "Discussion"}
            </h1>
          </div>
          <div className="topbar-right">
            <span className="live-indicator" /> Research workspace
          </div>
        </header>

        {activePage === "overview" && (
          <section className="dashboard-content">
            <div className="page-intro">

              <div className="global-market-stats">
                <div className="global-stat">
                  <span>Total Market Cap</span>
                  <strong>
                    {globalStats
                        ? formatPrice(globalStats.total_market_cap_usd)
                        : "—"}
                  </strong>
                </div>

                <div className="global-stat">
                  <span>24h Trading Volume</span>
                  <strong>
                    {globalStats
                        ? formatPrice(globalStats.total_volume_24h_usd)
                        : "—"}
                  </strong>
                </div>

                <div className="global-stat">
                    <span>BTC Dominance</span>
                    <strong>
                      {globalStats
                          ? `${globalStats.btc_dominance_pct.toFixed(2)}%`
                          : "—"}
                    </strong>
                </div>
              </div>

              <button
                className="primary-button"
                onClick={() => setActivePage("discussion")}
              >
                Start analysis
              </button>
            </div>

            <div className="research-section">
              <div className="research-panel">
                <div className="research-panel-content">
                  <div className="research-brand">
                    <span className="research-brand-small">CRYPTO RESEARCH</span>
                    <h3>Understand the market.</h3>
                    <p>
                      Analyze price movements, technical indicators and market developments,
                      or ask AI to investigate a question.
                    </p>
                  </div>

                  {showReportForm ? (
                    <ReportForm onClose={() => setShowReportForm(false)} onSubmit={(prompt) => handleReportSubmit(prompt)} />
                  ) : (
                    <div className="research-options">
                      <button
                        className="research-option"
                        onClick={() => setShowReportForm(true)}
                      >
                        <span>Generate market report</span>
                        <img className="option-bird" src={wingsDown} alt="" />
                      </button>

                      <button
                        className="research-option"
                        onClick={() => setActivePage("discussion")}
                      >
                        <span>Start a market discussion</span>
                        <img className="option-bird" src={wingsDown} alt="" />
                      </button>
                    </div>
                  )}
                  
                </div>
              </div>
            </div>

            <MarketWatch
              onSelectAsset={(asset) => {
                setInput(
                  `Analyze ${asset.name} (${asset.symbol}) and its current market conditions.`
                );
                setActivePage("discussion");
              }}
            />

            <MarketPerformance />
          </section>
        )}

        {activePage === "discussion" && (
          <section className="discussion-content">
            <div className="messages-container">
              <div className="messages">
                {messages.length === 0 ? (
                  <div className="discussion-welcome">
                    <span className="eyebrow">RESEARCH ASSISTANT</span>
                    <h2>What are we researching today?</h2>
                    <p>Generate cryptocurrency reports or discuss market developments.</p>
                    <div className="suggestions">
                      <button onClick={() => setInput("Generate a 7-day Bitcoin market report")}>
                        Generate a Bitcoin report →
                      </button>
                      <button onClick={() => setInput("Compare Bitcoin and Ethereum")}>
                        Compare Bitcoin and Ethereum →
                      </button>
                    </div>
                  </div>
                ) : (
                  messages.map((message, index) => (
                    <div className={`message-row ${message.role}`} key={index}>
                      <div className="message">
                        {message.role === "assistant" && message.intent && (
                          <span className="message-intent">{message.intent}</span>
                        )}
                        {typeof message.content === "string" ? (
                          <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {normalizeMarkdown(message.content)}
                          </ReactMarkdown>
                        ) : (
                          <MarketReportView report={message.content} />
                        )}
                      </div>
                    </div>
                  ))
                )}

                {loading && (
                  <div className="message-row assistant">
                    <div className="message loading-message">
                      <img src={drongoGif} alt="" className="loading-bird" />
                      <span>Analyzing market data ...</span>
                    </div>
                  </div>
                )}
              </div>
            </div>

            <form className="input-area" onSubmit={sendMessage}>
              <textarea
                value={input}
                onChange={(event) => {
                  setInput(event.target.value);
                  event.target.style.height = "28px";
                  event.target.style.height = `${Math.min(event.target.scrollHeight, 120)}px`;
                }}
                placeholder="Ask a question or request a market report..."
                rows={1}
                disabled={loading}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && !event.shiftKey) {
                    event.preventDefault();
                    sendMessage(event);
                  }
                }}
              />
              <button type="submit" disabled={loading || !input.trim()}>
                {loading ? "..." : "Send"}
              </button>
            </form>
          </section>
        )}

        {activePage === "reports" && (
          <ReportsPage userId={userId} handleReportSubmit={handleReportSubmit} />
        )}

        {(activePage === "analysis") && (
          <section className="empty-workspace">
            <span className="eyebrow">COMING NEXT</span>
            <h2>{activePage === "analysis" ? "Market analysis" : "Research reports"}</h2>
            <p>
              {activePage === "analysis"
                ? "Your market analysis workspace will be built here."
                : "Your generated research reports will be organized here."}
            </p>
            <button className="primary-button" onClick={() => setActivePage("discussion")}>
              Open discussion →
            </button>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
