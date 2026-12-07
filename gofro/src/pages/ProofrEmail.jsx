import { useState, useEffect } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { Mail, Send, Edit, CheckCircle, AlertTriangle, ExternalLink } from "lucide-react";

export default function ProofrEmail() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const profileId = searchParams.get("profile_id");
  const rank = parseInt(searchParams.get("rank"));

  const [draft, setDraft] = useState(null);
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState(null);
  
  const [editedSubject, setEditedSubject] = useState("");
  const [editedBody, setEditedBody] = useState("");
  const [editing, setEditing] = useState(false);

  useEffect(() => {
    if (!profileId || !rank) {
      navigate("/console/upload");
      return;
    }

    generateDraft();
  }, [profileId, rank]);

  const generateDraft = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch("http://localhost:5000/api/generate-email", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          profile_id: profileId,
          founder_rank: rank,
        }),
      });

      const data = await response.json();

      if (data.success) {
        setDraft(data);
        setEditedSubject(data.subject);
        setEditedBody(data.body);
      } else {
        setError(data.error || "Failed to generate email");
      }
    } catch (err) {
      setError("Failed to connect to server");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSend = async () => {
    if (!draft) return;

    setSending(true);
    setError(null);

    try {
      const response = await fetch("http://localhost:5000/api/send-email", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          draft_id: draft.draft_id,
          recipient_email: draft.recipient,
          subject: editedSubject,
          body: editedBody,
        }),
      });

      const data = await response.json();

      if (data.success) {
        setSent(true);
        setTimeout(() => {
          navigate("/console/tracker?profile_id=" + profileId);
        }, 2000);
      } else {
        setError(data.error || "Failed to send email");
      }
    } catch (err) {
      setError("Failed to connect to server");
      console.error(err);
    } finally {
      setSending(false);
    }
  };

  if (loading) {
    return (
      <div className="page">
        <div className="page__header">
          <h1>Generating Email...</h1>
        </div>
        <div className="card" style={{ textAlign: "center", padding: "48px" }}>
          <div className="spinner" style={{ width: "32px", height: "32px", margin: "0 auto 16px" }} />
          <p style={{ color: "var(--text-muted)", margin: 0 }}>
            Creating personalized draft...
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
        <button className="btn btn--secondary" onClick={() => navigate(-1)}>
          Go Back
        </button>
      </div>
    );
  }

  if (sent) {
    return (
      <div className="page">
        <div className="page__header">
          <h1>Email Sent!</h1>
        </div>
        <div className="banner banner--success" style={{ marginBottom: "24px" }}>
          <CheckCircle size={16} style={{ display: "inline", marginRight: "8px" }} />
          Email sent successfully (test mode). Redirecting to tracker...
        </div>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="page__header">
        <div>
          <h1>Review Email Draft</h1>
          <p className="page__subtitle">
            Review and edit before sending to {draft?.recipient_name}
          </p>
        </div>
      </div>

      {/* Recipient Info */}
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "12px" }}>
          <div>
            <div className="stat-card__label">TO</div>
            <p style={{ margin: "4px 0", fontSize: "15px", fontWeight: "600" }}>
              {draft?.recipient_name}
            </p>
            <code
              style={{
                fontSize: "13px",
                fontFamily: "var(--font-mono)",
                color: "var(--accent)",
                background: "var(--bg)",
                padding: "2px 8px",
                borderRadius: "4px",
              }}
            >
              {draft?.recipient}
            </code>
          </div>
          <span
            style={{
              padding: "4px 10px",
              background: "var(--accent-soft)",
              color: "var(--accent)",
              borderRadius: "6px",
              fontSize: "12px",
              fontWeight: "600",
            }}
          >
            Rank #{rank}
          </span>
        </div>
      </div>

      {/* Email Draft */}
      <div className="card template-card">
        <div>
          <div className="stat-card__label" style={{ marginBottom: "8px" }}>SUBJECT</div>
          {editing ? (
            <input
              type="text"
              value={editedSubject}
              onChange={(e) => setEditedSubject(e.target.value)}
              style={{
                width: "100%",
                padding: "12px",
                background: "var(--bg)",
                border: "1px solid var(--border)",
                borderRadius: "8px",
                color: "var(--text)",
                fontSize: "14px",
                fontFamily: "var(--font-ui)",
              }}
            />
          ) : (
            <p style={{ margin: "0", fontSize: "15px", fontWeight: "600", padding: "12px", background: "var(--bg)", borderRadius: "8px" }}>
              {editedSubject}
            </p>
          )}
        </div>

        <div>
          <div className="stat-card__label" style={{ marginBottom: "8px" }}>BODY</div>
          {editing ? (
            <textarea
              value={editedBody}
              onChange={(e) => setEditedBody(e.target.value)}
              rows={15}
              style={{
                width: "100%",
                padding: "12px",
                background: "var(--bg)",
                border: "1px solid var(--border)",
                borderRadius: "8px",
                color: "var(--text)",
                fontSize: "14px",
                fontFamily: "var(--font-ui)",
                lineHeight: "1.6",
                resize: "vertical",
              }}
            />
          ) : (
            <pre
              style={{
                margin: "0",
                padding: "12px",
                background: "var(--bg)",
                borderRadius: "8px",
                fontSize: "14px",
                lineHeight: "1.6",
                whiteSpace: "pre-wrap",
                fontFamily: "var(--font-ui)",
                color: "var(--text)",
              }}
            >
              {editedBody}
            </pre>
          )}
        </div>

        <div className="template-card__actions">
          <button
            className="btn btn--secondary"
            onClick={() => setEditing(!editing)}
          >
            <Edit size={16} />
            {editing ? "Done Editing" : "Edit Draft"}
          </button>
        </div>
      </div>

      {/* Facts Used */}
      <div className="card">
        <div className="stat-card__label" style={{ marginBottom: "12px" }}>
          <CheckCircle size={14} style={{ display: "inline", marginRight: "6px", verticalAlign: "middle" }} />
          Facts Used (Transparent AI)
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
          {draft?.facts_used?.map((fact, i) => (
            <div
              key={i}
              style={{
                padding: "10px 12px",
                background: "var(--bg)",
                borderRadius: "8px",
                borderLeft: "3px solid var(--accent)",
              }}
            >
              <p style={{ margin: "0 0 4px", fontSize: "13px", color: "var(--text)" }}>
                {fact.fact}
              </p>
              <p style={{ margin: "0", fontSize: "11px", color: "var(--text-muted)", fontFamily: "var(--font-mono)" }}>
                Source: {fact.source}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Warning Banner */}
      <div className="card" style={{ background: "var(--warning-soft)", borderColor: "rgba(251, 191, 36, 0.3)" }}>
        <div style={{ display: "flex", alignItems: "flex-start", gap: "12px" }}>
          <AlertTriangle size={20} style={{ color: "var(--warning)", flexShrink: 0 }} />
          <div>
            <p style={{ margin: "0 0 6px", fontSize: "13px", fontWeight: "600", color: "var(--warning)" }}>
              Test Mode Active
            </p>
            <p style={{ margin: "0", fontSize: "12px", color: "var(--warning)" }}>
              This email will be logged but NOT actually sent to the founder. Real emails are disabled for safety during the assignment.
            </p>
          </div>
        </div>
      </div>

      {/* Send Button */}
      <div style={{ display: "flex", gap: "12px" }}>
        <button
          className="btn btn--primary"
          onClick={handleSend}
          disabled={sending}
        >
          {sending ? (
            <>
              <div className="spinner" style={{ width: "16px", height: "16px" }} />
              Sending...
            </>
          ) : (
            <>
              <Send size={16} />
              Send Email (Test)
            </>
          )}
        </button>
        <button
          className="btn btn--secondary"
          onClick={() => navigate(-1)}
        >
          Back to Matches
        </button>
      </div>
    </div>
  );
}
