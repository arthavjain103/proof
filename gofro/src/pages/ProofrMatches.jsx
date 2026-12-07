import { useState, useEffect } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { Users, Mail, TrendingUp, Shield, ExternalLink } from "lucide-react";

export default function ProofrMatches() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const profileId = searchParams.get("profile_id") || localStorage.getItem("proofr_profile_id");

  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!profileId) {
      navigate("/console/upload");
      return;
    }

    fetchMatches();
  }, [profileId]);

  const fetchMatches = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch("http://localhost:5000/api/find-matches", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ profile_id: profileId, top_n: 10 }),
      });

      const data = await response.json();

      if (data.success) {
        setMatches(data.matches);
      } else {
        setError(data.error || "Failed to find matches");
      }
    } catch (err) {
      setError("Failed to connect to server");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const getConfidenceBadge = (confidence) => {
    const colors = {
      Verified: { bg: "var(--success-soft)", text: "var(--success)" },
      Likely: { bg: "var(--info-soft)", text: "var(--info)" },
      Guess: { bg: "var(--warning-soft)", text: "var(--warning)" },
    };
    const color = colors[confidence] || colors.Guess;

    return (
      <span
        style={{
          padding: "3px 8px",
          borderRadius: "6px",
          fontSize: "11px",
          fontWeight: "700",
          textTransform: "uppercase",
          background: color.bg,
          color: color.text,
        }}
      >
        {confidence}
      </span>
    );
  };

  if (loading) {
    return (
      <div className="page">
        <div className="page__header">
          <h1>Finding Matches...</h1>
        </div>
        <div className="card" style={{ textAlign: "center", padding: "48px" }}>
          <div className="spinner" style={{ width: "32px", height: "32px", margin: "0 auto 16px" }} />
          <p style={{ color: "var(--text-muted)", margin: 0 }}>
            Analyzing 250+ Indian startups...
          </p>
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
        <button className="btn btn--secondary" onClick={() => navigate("/console/upload")}>
          Go Back
        </button>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="page__header">
        <div>
          <h1>Your Matches</h1>
          <p className="page__subtitle">
            Top {matches.length} founders ranked by relevance to your profile
          </p>
        </div>
      </div>

      <div className="stat-grid">
        <div className="stat-card">
          <div className="stat-card__label">Total Matches</div>
          <div className="stat-card__value">{matches.length}</div>
        </div>
        <div className="stat-card stat-card--success">
          <div className="stat-card__label">Verified Emails</div>
          <div className="stat-card__value">
            {matches.filter((m) => m.confidence === "Verified").length}
          </div>
        </div>
        <div className="stat-card stat-card--info">
          <div className="stat-card__label">Likely Emails</div>
          <div className="stat-card__value">
            {matches.filter((m) => m.confidence === "Likely").length}
          </div>
        </div>
        <div className="stat-card stat-card--warning">
          <div className="stat-card__label">Avg Match Score</div>
          <div className="stat-card__value">
            {matches.length > 0
              ? Math.round(matches.reduce((sum, m) => sum + m.match_score, 0) / matches.length)
              : 0}
          </div>
        </div>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
        {matches.map((match, index) => (
          <div key={index} className="card" style={{ padding: "20px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "16px" }}>
              <div>
                <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "6px" }}>
                  <span
                    style={{
                      fontFamily: "var(--font-mono)",
                      fontSize: "11px",
                      fontWeight: "700",
                      color: "var(--text-muted)",
                      background: "var(--bg)",
                      padding: "3px 8px",
                      borderRadius: "6px",
                    }}
                  >
                    #{match.final_rank}
                  </span>
                  <h3 style={{ margin: 0, fontSize: "18px", fontWeight: "700" }}>
                    {match.company}
                  </h3>
                </div>
                <p style={{ margin: "0 0 8px", fontSize: "14px", color: "var(--text-muted)" }}>
                  <Users size={14} style={{ display: "inline", marginRight: "6px", verticalAlign: "middle" }} />
                  {match.founders}
                </p>
                <div style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "13px" }}>
                  <span style={{ fontFamily: "var(--font-mono)", color: "var(--text-muted)" }}>
                    {match.domain}
                  </span>
                  <ExternalLink size={12} style={{ color: "var(--text-muted)" }} />
                </div>
              </div>

              <div style={{ textAlign: "right" }}>
                <div
                  style={{
                    fontSize: "24px",
                    fontWeight: "700",
                    fontFamily: "var(--font-mono)",
                    color: "var(--accent)",
                    marginBottom: "4px",
                  }}
                >
                  {match.match_score}
                </div>
                <div style={{ fontSize: "11px", color: "var(--text-muted)" }}>MATCH SCORE</div>
              </div>
            </div>

            <div style={{ marginBottom: "16px" }}>
              <div className="stat-card__label" style={{ marginBottom: "8px" }}>
                <TrendingUp size={14} style={{ display: "inline", marginRight: "6px", verticalAlign: "middle" }} />
                Why this match
              </div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
                {match.reasons.map((reason, i) => (
                  <span
                    key={i}
                    style={{
                      padding: "5px 10px",
                      background: "var(--accent-soft)",
                      color: "var(--accent)",
                      borderRadius: "6px",
                      fontSize: "12px",
                      fontWeight: "500",
                    }}
                  >
                    {reason}
                  </span>
                ))}
              </div>
            </div>

            <div style={{ marginBottom: "16px" }}>
              <div className="stat-card__label" style={{ marginBottom: "8px" }}>
                <Mail size={14} style={{ display: "inline", marginRight: "6px", verticalAlign: "middle" }} />
                Email ({match.all_emails.length} found)
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
                <code
                  style={{
                    padding: "6px 12px",
                    background: "var(--bg)",
                    borderRadius: "6px",
                    fontSize: "13px",
                    fontFamily: "var(--font-mono)",
                    color: "var(--accent)",
                  }}
                >
                  {match.primary_email || "No email found"}
                </code>
                {getConfidenceBadge(match.confidence)}
              </div>
            </div>

            <div style={{ display: "flex", gap: "12px" }}>
              <button
                className="btn btn--primary"
                onClick={() =>
                  navigate(`/console/email?profile_id=${profileId}&rank=${match.final_rank}`)
                }
              >
                <Mail size={16} />
                Generate Email
              </button>
              <button
                className="btn btn--secondary"
                onClick={() => window.open(`https://${match.domain}`, "_blank")}
              >
                <ExternalLink size={16} />
                Visit Website
              </button>
            </div>
          </div>
        ))}
      </div>

      {matches.length === 0 && (
        <div className="card" style={{ textAlign: "center", padding: "48px" }}>
          <p style={{ color: "var(--text-muted)", margin: 0 }}>
            No matches found. Try uploading a different resume.
          </p>
        </div>
      )}
    </div>
  );
}
