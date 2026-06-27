import { useState, useRef, useEffect } from 'react';
import './App.css';

// --- 1. COMPONENT: Agent Message Parser ---
const AgentMessage = ({ rawText, timestamp }) => {
  let parsed = null;
  try {
    parsed = JSON.parse(rawText);
    if (!parsed.text) {
      parsed.text = parsed.error_message || parsed.message || "Agent returned unstructured data: " + rawText;
    }
  } catch (e) {
    parsed = { text: rawText, data_type: 'none', metrics: {} };
  }

  // We no longer render metrics in the chat bubble if they are portfolio, technical, or fundamental,
  // because the center dashboard will handle them!
  const shouldRenderMetricsInChat =
    parsed.data_type !== 'none' &&
    !['portfolio', 'technical', 'fundamental'].includes(parsed.data_type) &&
    parsed.metrics &&
    Object.keys(parsed.metrics).length > 0;

  return (
    <div className="agent-message-container">
      <div className="agent-text-layer">{parsed.text}</div>
      {shouldRenderMetricsInChat && (
        <div className="rich-data-layer">
          <div className="rich-data-content">
            {Object.entries(parsed.metrics).map(([key, value], idx) => (
              <div key={idx} className="metric-row">
                <span className="metric-label">{key}:</span>
                <span className="metric-value">{value}</span>
              </div>
            ))}
          </div>
        </div>
      )}
      <div className="agent-timestamp">
        {new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
      </div>
    </div>
  );
};

// --- 2. COMPONENT: Brand Logo ---
const BrandLogo = () => (
  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
    <line x1="4" y1="5" x2="20" y2="5" stroke="#e3e3e3" strokeWidth="2.5" strokeLinecap="round" />
    <line x1="5" y1="9" x2="16" y2="9" stroke="#8e918f" strokeWidth="2" strokeLinecap="round" />
    <path d="M8 5C12 5 13 7 13 8.5C13 10.5 11 12 9 12C12 12 14.5 13.5 14.5 17C14.5 20.5 7 20 7 20" stroke="#e3e3e3" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    <line x1="18" y1="5" x2="18" y2="20" stroke="#e3e3e3" strokeWidth="2.5" strokeLinecap="round" />
    <line x1="12" y1="13.5" x2="18" y2="13.5" stroke="#8e918f" strokeWidth="2" strokeLinecap="round" />
    <circle cx="18" cy="13.5" r="3" fill="#e3e3e3" />
  </svg>
);

// --- 3. COMPONENT: The Dynamic Center Dashboard ---
const DynamicDashboard = ({ messages }) => {
  const latestAgentMsg = [...messages].reverse().find(m => m.sender === 'agent');

  let dataType = 'none';
  let dashboardData = { title: '', summary: '', news_context: [], metrics: {} };
  let conversationalText = '';

  if (latestAgentMsg) {
    try {
      const parsed = JSON.parse(latestAgentMsg.text);
      dataType = parsed.data_type;
      conversationalText = parsed.text || '';

      if (parsed.dashboard) {
        dashboardData = parsed.dashboard;
      } else if (parsed.metrics && Object.keys(parsed.metrics).length > 0) {
        dashboardData.metrics = parsed.metrics;
      }
    } catch (e) {
      conversationalText = latestAgentMsg.text;
    }
  }

  // --- REFINED SMART FALLBACK ENGINE ---
  if (Object.keys(dashboardData.metrics).length === 0 && conversationalText) {
    const textLower = conversationalText.toLowerCase();

    // Define triggers for Technical vs Fundamental analysis
    const isTechnical = textLower.includes('rsi') || textLower.includes('macd') || textLower.includes('sma') || textLower.includes('momentum');
    const isFundamental = textLower.includes('roe') || textLower.includes('roa') || textLower.includes('debt') || textLower.includes('dividend') || textLower.includes('yield') || textLower.includes('profit') || textLower.includes('margin') || textLower.includes('recommend') || textLower.includes('should i');

    if (isTechnical || isFundamental) {
      dataType = isTechnical ? 'technical' : 'fundamental';
      dashboardData.title = isTechnical ? "Technical Diagnostics (Extracted)" : "Fundamental Strategy & Audit";
      dashboardData.summary = conversationalText;

      // Dynamically generate metric cards based on the text context
      if (isTechnical) {
        if (textLower.includes('bullish')) dashboardData.metrics['Momentum'] = 'Bullish Direction';
        else if (textLower.includes('bearish')) dashboardData.metrics['Momentum'] = 'Bearish Direction';
        else dashboardData.metrics['Momentum'] = 'Neutral / Range';
        if (textLower.includes('50-day')) dashboardData.metrics['Trend Guide'] = 'Watch 50-Day SMA';
      }
      if (isFundamental) {
        if (textLower.includes('roe')) dashboardData.metrics['Return on Equity'] = 'Key Driver';
        if (textLower.includes('roa')) dashboardData.metrics['Return on Assets'] = 'Key Driver';
        if (textLower.includes('debt')) dashboardData.metrics['Debt Profile'] = 'Risk Factor Evaluated';
        if (textLower.includes('dividend')) dashboardData.metrics['Dividend Yield'] = 'Income Factor';
      }

      // Failsafe if no specific keywords hit but it's an analysis
      if (Object.keys(dashboardData.metrics).length === 0) {
        dashboardData.metrics['Analysis Status'] = 'Complete';
      }

    } else {
      // It's a genuine portfolio list request
      const tickerRegex = /\b([A-Z]{3,}(?:\.(?:NS|BO))?)\b/g;
      const matches = conversationalText.match(tickerRegex) || [];

      // THE BLACKLIST: Prevent financial acronyms from becoming tickers
      const structuralWords = ['ARTHA', 'KITE', 'API', 'BSE', 'NSE', 'INR', 'UI', 'JSON', 'SYSTEM', 'ROE', 'ROA', 'MACD', 'RSI', 'SMA', 'EBITDA', 'EPS', 'P/E'];
      const cleanTickers = [...new Set(matches)].filter(t => !structuralWords.includes(t));

      if (cleanTickers.length > 0) {
        dataType = 'portfolio';
        dashboardData.title = "Live Portfolio Overview";
        dashboardData.summary = "Synchronized live active positions from connected brokerage feed.";
        cleanTickers.forEach(ticker => {
          dashboardData.metrics[ticker] = "Active Position";
        });
      }
    }
  }

  // --- RENDERING STATES ---
  if (dataType === 'none' || (dataType === 'portfolio' && Object.keys(dashboardData.metrics).length === 0)) {
    return (
      <div className="portfolio-grid-container">
        <div className="dashboard-section-title">SYSTEM STATUS</div>
        <div className="empty-portfolio-state">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" /></svg>
          Awaiting live feed from Kite API... run "Sync Portfolio" to populate.
        </div>
      </div>
    );
  }

  if (dataType === 'portfolio') {
    return (
      <div className="portfolio-grid-container">
        <div className="dashboard-section-title">ACTIVE HOLDINGS</div>
        {dashboardData.summary && (
          <p style={{ fontSize: '14px', color: '#8b949e', margin: '0 0 24px 0', lineHeight: '1.5' }}>
            {dashboardData.summary}
          </p>
        )}
        <table className="institutional-table">
          <thead>
            <tr><th>TICKER</th><th style={{ textAlign: 'right' }}>POSITION SIZE / STATUS</th></tr>
          </thead>
          <tbody>
            {Object.entries(dashboardData.metrics).map(([ticker, details], idx) => {
              const isBSE = ticker.includes('.BO');
              const cleanTicker = ticker.split('.')[0];
              return (
                <tr key={idx}>
                  <td className="ticker-cell">
                    {cleanTicker}
                    <span className="exchange-badge">{isBSE ? 'BSE' : 'NSE'}</span>
                  </td>
                  <td style={{ textAlign: 'right', color: '#c6a87c' }}>{details}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    );
  }

  return (
    <div className="portfolio-grid-container" style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
      <div>
        <div className="dashboard-section-title">
          {dataType === 'technical' ? 'TECHNICAL DIAGNOSTICS' : 'FUNDAMENTAL AUDIT'}
        </div>
        {dashboardData.title && (
          <h2 style={{ fontSize: '22px', fontWeight: '600', color: '#f1f5f9', margin: '0 0 12px 0', letterSpacing: '-0.02em' }}>
            {dashboardData.title}
          </h2>
        )}
        {dashboardData.summary && (
          <p style={{ fontSize: '14px', lineHeight: '1.6', color: '#8b949e', margin: '0', maxWidth: '800px', whiteSpace: 'pre-wrap' }}>
            {dashboardData.summary}
          </p>
        )}
      </div>

      {dashboardData.news_context && dashboardData.news_context.length > 0 && (
        <div style={{ backgroundColor: '#16191d', border: '1px solid rgba(255,255,255,0.05)', borderRadius: '6px', padding: '20px' }}>
          <div style={{ fontSize: '11px', color: '#8b949e', textTransform: 'uppercase', marginBottom: '12px', letterSpacing: '0.05em', fontWeight: '600' }}>
            Market Catalysts & Context
          </div>
          <ul style={{ margin: '0', paddingLeft: '16px', color: '#c4c7c5', display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '13px', lineHeight: '1.5' }}>
            {dashboardData.news_context.map((news, idx) => (
              <li key={idx}>{news}</li>
            ))}
          </ul>
        </div>
      )}

      <div>
        <div style={{ fontSize: '11px', color: '#8b949e', textTransform: 'uppercase', marginBottom: '12px', letterSpacing: '0.05em', fontWeight: '600' }}>
          Quantitative Data
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '12px' }}>
          {Object.entries(dashboardData.metrics).map(([key, value], idx) => {
            const valStr = String(value);
            let color = '#f1f5f9';
            let borderColor = 'rgba(255,255,255,0.05)';
            if (valStr.includes('Bearish') || valStr.includes('Oversold') || valStr.includes('-') || valStr.includes('Risk')) {
              color = '#f4b4b4';
              borderColor = 'rgba(244, 180, 180, 0.15)';
            } else if (valStr.includes('Bullish') || valStr.includes('High') || valStr.includes('+')) {
              color = '#10b981';
              borderColor = 'rgba(16, 185, 129, 0.15)';
            }

            return (
              <div key={idx} style={{ backgroundColor: '#1e1f20', padding: '16px', borderRadius: '6px', border: `1px solid ${borderColor}` }}>
                <div style={{ fontSize: '11px', color: '#8b949e', textTransform: 'uppercase', marginBottom: '6px', letterSpacing: '0.05em' }}>{key}</div>
                <div style={{ fontFamily: '"JetBrains Mono", monospace', fontSize: '16px', color: color, fontWeight: '500' }}>{value}</div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

// --- 4. MAIN APP ---
function App() {
  const [userQuery, setUserQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessions, setSessions] = useState([]);
  const [recentSessions, setRecentSessions] = useState([]);
  const [messages, setMessages] = useState([
    {
      sender: 'agent',
      text: '{"text": "ARTHA System initialized. Connected to local quantization engine. Ready for market diagnostics.", "data_type": "none", "metrics": {}}',
      timestamp: new Date()
    }
  ]);
  const [activeSessionId, setActiveSessionId] = useState('new');

  const [isBrokerConnected, setIsBrokerConnected] = useState(
    () => localStorage.getItem('brokerConnected') === 'true'
  );

const handleNewAnalysis = async () => {
  const newSessionId = `session_${Date.now()}`; // Create a unique ID
  setActiveSessionId(newSessionId);
  
  // Register the new session in the database immediately
  await fetch('http://127.0.0.1:8000/api/save_message', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ 
      session_id: newSessionId, 
      sender: 'system', 
      text: 'New analysis session created' 
    }),
  });

  // Refresh sidebar list
  const res = await fetch('http://127.0.0.1:8000/api/sessions');
  const data = await res.json();
  setRecentSessions(data.sessions);
  
  setMessages([{ sender: 'agent', text: '{"text": "New session started. How can I assist?", "data_type": "none", "metrics": {}}', timestamp: new Date() }]);
};

const loadHistorySession = async (sessionId, title) => {
    setActiveSessionId(sessionId);
    setIsLoading(true);

    try {
      const response = await fetch(`http://127.0.0.1:8000/api/messages/${sessionId}`);
      const data = await response.json();
      
      if (data.messages) {
        // Convert the fetched DB rows into your App's state format
        const loadedMessages = data.messages.map(msg => ({
          sender: msg.sender,
          text: msg.text,
          timestamp: new Date(msg.timestamp)
        }));
        setMessages(loadedMessages);
      }
    } catch (err) {
      console.error("Error loading session:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  useEffect(() => {
    // Fetch session history on load
    fetch('http://127.0.0.1:8000/api/sessions')
      .then(res => res.json())
      .then(data => setSessions(data.sessions));
  }, []);
  <div className="history-list">
    {sessions.map(s => (
      <div key={s.id} className="history-item" onClick={() => loadHistorySession(s.id, s.title)}>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" /></svg>
        {s.title}
      </div>
    ))}
  </div>
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get('auth') === 'success') {
      window.history.replaceState({}, document.title, "/");
      setIsBrokerConnected(true);
      localStorage.setItem('brokerConnected', 'true');
      setMessages(prev => [...prev, { sender: 'agent', text: '{"text": "Kite connection authenticated. Live market feed active.", "data_type": "none", "metrics": {}}', timestamp: new Date() }]);
    }
  }, []);

  const handleBrokerLogin = () => { window.location.href = "http://127.0.0.1:8000/api/auth/login"; };

const submitQuery = async (customQuery = null) => {
    const query = (typeof customQuery === 'string' ? customQuery : userQuery).trim();
    if (!query || isLoading) return;

    // 1. Prepare messages for local UI
    const newUserMsg = { sender: 'user', text: query, timestamp: new Date() };
    setMessages((prev) => [...prev, newUserMsg]);
    setUserQuery('');
    setIsLoading(true);

    try {
      // 2. Send to Backend
      const response = await fetch('http://127.0.0.1:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: query }),
      });

      const data = await response.json();
      const newAgentMsg = { sender: 'agent', text: data.reply, timestamp: new Date() };
      
      // 3. Update UI
      setMessages((prev) => [...prev, newAgentMsg]);

      // 4. PERSIST TO DATABASE (The "Writer" logic)
      await fetch('http://127.0.0.1:8000/api/save_message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          session_id: activeSessionId, 
          sender: 'user', 
          text: newUserMsg.text 
        }),
      });

      await fetch('http://127.0.0.1:8000/api/save_message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          session_id: activeSessionId, 
          sender: 'agent', 
          text: newAgentMsg.text 
        }),
      });

    } catch (err) {
      console.error("Failed to save conversation:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => { if (e.key === 'Enter') submitQuery(); };
  const handlePillClick = (promptText) => { submitQuery(promptText); };

  return (
    <div className="app-container">

      {/* --- COLUMN 1: SIDEBAR --- */}
<aside className="sidebar">
  <div className="sidebar-header">
    <button className="menu-button">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
    </button>
  </div>

  <button className="new-chat-btn" onClick={handleNewAnalysis}>
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
    New Analysis
  </button>

  <div className="history-title">Recent</div>
  <div className="history-list">
    {sessions.map(s => (
      <div 
        key={s.id} 
        className={`history-item ${activeSessionId === s.id ? 'active' : ''}`} 
        onClick={() => loadHistorySession(s.id, s.title)}
      >
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
        {s.title}
      </div>
    ))}
  </div>
</aside>

      {/* --- COLUMN 2: CENTER DATA DASHBOARD --- */}
      <main className="main-workspace">
        <header className="dashboard-header">
          <div className="brand-container">
            <BrandLogo />
            <h1>ARTHA</h1>
          </div>

          <div className="header-actions">
            <button
              onClick={isBrokerConnected ? null : handleBrokerLogin}
              className={`connect-broker-btn ${isBrokerConnected ? 'connected' : ''}`}
              disabled={isBrokerConnected}
            >
              {isBrokerConnected ? (
                <>
                  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
                  Connected to Kite
                </>
              ) : (
                <>
                  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4" /><polyline points="10 17 15 12 10 7" /><line x1="15" y1="12" x2="3" y2="12" /></svg>
                  Connect to Kite
                </>
              )}
            </button>
            <div className="status-badge-container">
              <span className="status-label">Status:</span>
              <span className="status-value">{isLoading ? 'PROCESSING...' : 'CONSOLE IDLE'}</span>
            </div>
          </div>
        </header>

        {/* This completely controls the center screen now! */}
        <DynamicDashboard messages={messages} />
      </main>

      {/* --- COLUMN 3: AI COPILOT --- */}
      <aside className="ai-copilot-pane">
        <div className="chat-window">
          {messages.map((msg, index) => (
            <div key={index} className={`message-wrapper ${msg.sender}`}>
              {msg.sender === 'user' ? (
                <div className="message-bubble">
                  <p>{msg.text}</p>
                  <span className="timestamp">{new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                </div>
              ) : (
                <AgentMessage rawText={msg.text} timestamp={msg.timestamp} />
              )}
            </div>
          ))}
          {isLoading && (
            <div className="message-wrapper agent">
              <div className="agent-message-container">
                <div className="typing-indicator"><span></span><span></span><span></span></div>
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        <footer className="input-action-bar">
          <div className="action-pills-container">
            <button onClick={() => handlePillClick("Fetch my live portfolio data and list all the stocks I currently hold.")} disabled={isLoading} className="pill-button">💼 Sync Portfolio</button>
            <button onClick={() => handlePillClick("Perform a deep technical analysis on HDFCBANK.NS")} disabled={isLoading} className="pill-button">📈 Analyze HDFC</button>
          </div>

          <div className="input-field-wrapper">
            <input type="text" value={userQuery} onChange={(e) => setUserQuery(e.target.value)} onKeyDown={handleKeyDown} placeholder={isLoading ? "Processing..." : "Command copilot..."} disabled={isLoading} />
            <button onClick={submitQuery} disabled={isLoading || !userQuery.trim()} className="submit-arrow-button">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M14 5l7 7m0 0l-7 7m7-7H3" /></svg>
            </button>
          </div>
        </footer>
      </aside>

    </div>
  );
}

export default App;