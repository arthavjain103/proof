import { useState, useEffect } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { Mail, Clock, CheckCircle, XCircle, MessageSquare, Calendar } from "lucide-react";

export default function ProofrTracker() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const profileId = searchParams.get("profile_id") || localStorage.getItem("proofr_profile_id");

  const [outreach, setOutreach] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!profileId) {
      navigate("/console/upload");
      return;
    }

    fetchOutreach();
  }, [profileId]);

  const fetchOutreach = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(
        `http://localhost:5000/api/outreach-tracker?profile_id=${profileId}`
      );

      const data = await response.json();

      if (data.success) {
        setOutreach(data.outreach);
      } else {
        setError(data.error || "Failed to load outreach");
      }
    } catch (err) {
      setError("Failed to connect to server");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status) => {
    const statusMap = {
      sent: { icon: Mail, color: "var(--info)", bg: "var(--info-soft)", label: "Sent" },
      test_sent: { icon: CheckCircle, color: "var(--success)", bg: "var(--success-soft)", label: "Test Sent" },
      replied: { icon: MessageSquare, color: "var(--success)", bg: "var(--success-soft)", label: "Replied" },
      scheduled: { icon: Clock, color: "var(--warning)", bg: "var(--warning-soft)", label: "Scheduled" },
      bounced: { icon: XCircle, color: "var(--danger)", bg: "var(--danger-soft)", label: "Bounced" },
    };

    const config = statusMap[status] || statusMap.sent;
    const Icon = config.icon;

    return (
      <span
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: "6px",
          padding: "4px 10px",
          borderRadius: "6px",
          fontSize: "12px",
          fontWeight: "600",
          background: config.bg,
          color: config.color,
        }}
      >
        <Icon size={14} />
        {config.label}
      </span>
    );
  };

  const formatDate = (isoString) => {
    const date = new Date(isoString);
    return new Intl.DateTimeFormat("en-US", {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    }).format(date);
  };

  if (loading) {
    return (
      <div className="page">
        <div className="page__header">
          <h1>Loading Tracker...</h1>
        </div>
        <div className="card" style={{ textAlign: "center", padding: "48px" }}>
          <div className="spinner" style={{ width: "32px", height: "32px", margin: "0 auto 16px" }} />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="page">
        <div className="page__header">
          <h1>Error</h1>
        </div>
        <div className="banner banner--error">{error}</div>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="page__header">
        <div>
          <h1>Outreach Tracker</h1>
          <p className="page__subtitle">
            Track all your sent emails and responses
          </p>
        </div>
        <button
          className="btn btn--primary"
          onClick={() => navigate(`/console/matches?profile_id=${profileId}`)}
        >
          <Mail size={16} />
          Find More Matches
        </button>
      </div>

      <div className="stat-grid">
        <div className="stat-card">
          <div className="stat-card__label">Total Sent</div>
          <div className="stat-card__value">{outreach.length}</div>
        </div>
        <div className="stat-card stat-card--success">
          <div className="stat-card__label">Replied</div>
          <div className="stat-card__value">
            {outreach.filter((o) => o.status === "replied").length}
          </div>
        </div>
        <div className="stat-card stat-card--warning">
          <div className="stat-card__label">Pending</div>
          <div className="stat-card__value">
            {outreach.filter((o) => o.status === "sent" || o.status === "test_sent").length}
          </div>
        </div>
        <div className="stat-card stat-card--info">
          <div className="stat-card__label">Reply Rate</div>
          <div className="stat-card__value">
            {outreach.length > 0
              ? Math.round((outreach.filter((o) => o.status === "replied").length / outreach.length) * 100)
              : 0}
            %
          </div>
        </div>
      </div>

      {outreach.length === 0 ? (
        <div className="card" style={{ textAlign: "center", padding: "48px" }}>
          <Mail size={48} style={{ color: "var(--text-muted)", margin: "0 auto 16px" }} />
          <p style={{ fontSize: "15px", marginBottom: "8px", color: "var(--text)" }}>
            No outreach yet
          </p>
          <p style={{ fontSize: "13px", color: "var(--text-muted)", margin: "0 0 24px" }}>
            Start by finding matches and sending your first email
          </p>
          <button
            className="btn btn--primary"
            onClick={() => navigate(`/console/matches?profile_id=${profileId}`)}
          >
            Find Matches
          </button>
        </div>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
          {outreach.map((item, index) => (
            <div key={index} className="card" style={{ padding: "20px" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "16px" }}>
                <div style={{ flex: 1 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "8px" }}>
                    <h3 style={{ margin: 0, fontSize: "17px", fontWeight: "700" }}>
                      {item.founder_name || "Founder"}
                    </h3>
                    {getStatusBadge(item.status)}
                  </div>
                  <p style={{ margin: "0 0 4px", fontSize: "14px", color: "var(--text-muted)" }}>
                    {item.company}
                  </p>
                  <code
                    style={{
                      fontSize: "12px",
                      fontFamily: "var(--font-mono)",
                      color: "var(--accent)",
                      background: "var(--bg)",
                      padding: "2px 8px",
                      borderRadius: "4px",
                    }}
                  >
                    {item.recipient}
                  </code>
                </div>

                <div style={{ textAlign: "right" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: "6px", fontSize: "12px", color: "var(--text-muted)", fontFamily: "var(--font-mono)" }}>
                    <Clock size={12} />
                    {formatDate(item.sent_at)}
                  </div>
                </div>
              </div>

              <div style={{ marginBottom: "12px" }}>
                <div className="stat-card__label" style={{ marginBottom: "6px" }}>SUBJECT</div>
                <p style={{ margin: "0", fontSize: "14px", color: "var(--text)" }}>
                  {item.subject}
                </p>
              </div>

              <details>
                <summary
                  style={{
                    cursor: "pointer",
                    fontSize: "13px",
                    color: "var(--accent)",
                    fontWeight: "600",
                    padding: "8px 0",
                    userSelect: "none",
                  }}
                >
                  View Email Body
                </summary>
                <pre
                  style={{
                    margin: "12px 0 0",
                    padding: "12px",
                    background: "var(--bg)",
                    borderRadius: "8px",
                    fontSize: "13px",
                    lineHeight: "1.6",
                    whiteSpace: "pre-wrap",
                    fontFamily: "var(--font-ui)",
                    color: "var(--text-muted)",
                    maxHeight: "300px",
                    overflow: "auto",
                  }}
                >
                  {item.body}
                </pre>
              </details>

              {item.notes && (
                <div style={{ marginTop: "12px", padding: "10px", background: "var(--accent-soft)", borderRadius: "8px", borderLeft: "3px solid var(--accent)" }}>
                  <div className="stat-card__label" style={{ marginBottom: "4px", color: "var(--accent)" }}>
                    <MessageSquare size={12} style={{ display: "inline", marginRight: "6px", verticalAlign: "middle" }} />
                    NOTES
                  </div>
                  <p style={{ margin: "0", fontSize: "13px", color: "var(--accent)" }}>
                    {item.notes}
                  </p>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
