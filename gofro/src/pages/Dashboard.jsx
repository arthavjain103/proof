import { useNavigate } from "react-router-dom";
import { Upload, Users, Mail, TrendingUp } from "lucide-react";

export default function Dashboard() {
  const navigate = useNavigate();
  const profileId = localStorage.getItem("proofr_profile_id");

  return (
    <div className="page">
      <div className="page__header">
        <div>
          <h1>Proofr Dashboard</h1>
          <p className="page__subtitle">
            Smart cold outreach for India's startup ecosystem
          </p>
        </div>
      </div>

      <div
        className="card"
        style={{
          background: "var(--accent-soft)",
          borderColor: "rgba(45, 212, 191, 0.3)",
          marginBottom: "24px",
        }}
      >
        <h3
          style={{
            margin: "0 0 8px",
            fontSize: "16px",
            fontWeight: "700",
            color: "var(--accent)",
          }}
        >
          Welcome to Proofr
        </h3>
        <p style={{ margin: "0", fontSize: "13px", color: "var(--accent)" }}>
          Connect with founders at India's most promising startups. Find
          verified emails, discover connections, and send personalized outreach.
        </p>
      </div>

      <section className="page__section">
        <h2 style={{ fontSize: "18px", fontWeight: "700", margin: "0 0 16px" }}>
          Get Started
        </h2>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
            gap: "16px",
          }}
        >
          <div
            className="card"
            style={{
              cursor: "pointer",
              transition: "transform 0.2s, box-shadow 0.2s",
            }}
            onClick={() => navigate("/console/upload")}
            onMouseEnter={(e) =>
              (e.currentTarget.style.transform = "translateY(-4px)")
            }
            onMouseLeave={(e) =>
              (e.currentTarget.style.transform = "translateY(0)")
            }
          >
            <div
              style={{
                width: "40px",
                height: "40px",
                borderRadius: "10px",
                background: "var(--accent-soft)",
                display: "grid",
                placeItems: "center",
                marginBottom: "12px",
              }}
            >
              <Upload size={20} style={{ color: "var(--accent)" }} />
            </div>
            <h3
              style={{ margin: "0 0 6px", fontSize: "16px", fontWeight: "700" }}
            >
              1. Upload Resume
            </h3>
            <p
              style={{
                margin: "0",
                fontSize: "13px",
                color: "var(--text-muted)",
                lineHeight: "1.6",
              }}
            >
              Upload your PDF resume to extract your skills, education, and
              experience
            </p>
          </div>

          <div
            className="card"
            style={{
              cursor: "pointer",
              transition: "transform 0.2s",
              opacity: profileId ? 1 : 0.5,
            }}
            onClick={() =>
              profileId && navigate(`/console/matches?profile_id=${profileId}`)
            }
            onMouseEnter={(e) =>
              profileId &&
              (e.currentTarget.style.transform = "translateY(-4px)")
            }
            onMouseLeave={(e) =>
              (e.currentTarget.style.transform = "translateY(0)")
            }
          >
            <div
              style={{
                width: "40px",
                height: "40px",
                borderRadius: "10px",
                background: "var(--info-soft)",
                display: "grid",
                placeItems: "center",
                marginBottom: "12px",
              }}
            >
              <Users size={20} style={{ color: "var(--info)" }} />
            </div>
            <h3
              style={{ margin: "0 0 6px", fontSize: "16px", fontWeight: "700" }}
            >
              2. Find Matches
            </h3>
            <p
              style={{
                margin: "0",
                fontSize: "13px",
                color: "var(--text-muted)",
                lineHeight: "1.6",
              }}
            >
              AI matches your profile with 250+ Indian startups and founders
            </p>
          </div>

          <div
            className="card"
            style={{
              cursor: "pointer",
              transition: "transform 0.2s",
              opacity: profileId ? 1 : 0.5,
            }}
            onClick={() =>
              profileId && navigate(`/console/tracker?profile_id=${profileId}`)
            }
            onMouseEnter={(e) =>
              profileId &&
              (e.currentTarget.style.transform = "translateY(-4px)")
            }
            onMouseLeave={(e) =>
              (e.currentTarget.style.transform = "translateY(0)")
            }
          >
            <div
              style={{
                width: "40px",
                height: "40px",
                borderRadius: "10px",
                background: "var(--success-soft)",
                display: "grid",
                placeItems: "center",
                marginBottom: "12px",
              }}
            >
              <Mail size={20} style={{ color: "var(--success)" }} />
            </div>
            <h3
              style={{ margin: "0 0 6px", fontSize: "16px", fontWeight: "700" }}
            >
              3. Track Outreach
            </h3>
            <p
              style={{
                margin: "0",
                fontSize: "13px",
                color: "var(--text-muted)",
                lineHeight: "1.6",
              }}
            >
              Monitor sent emails, replies, and manage your outreach pipeline
            </p>
          </div>
        </div>
      </section>

      <section className="page__section">
        <h2 style={{ fontSize: "18px", fontWeight: "700", margin: "0 0 16px" }}>
          Platform Stats
        </h2>

        <div className="stat-grid">
          <div className="stat-card">
            <div className="stat-card__label">Startups</div>
            <div className="stat-card__value">250+</div>
            <div className="stat-card__hint">verified companies</div>
          </div>

          <div className="stat-card stat-card--success">
            <div className="stat-card__label">Founders</div>
            <div className="stat-card__value">500+</div>
            <div className="stat-card__hint">with emails</div>
          </div>

          <div className="stat-card stat-card--info">
            <div className="stat-card__label">Match Rate</div>
            <div className="stat-card__value">60%</div>
            <div className="stat-card__hint">avg accuracy</div>
          </div>

          <div className="stat-card stat-card--warning">
            <div className="stat-card__label">Confidence</div>
            <div className="stat-card__value">3</div>
            <div className="stat-card__hint">levels (V/L/G)</div>
          </div>
        </div>
      </section>

      <section className="card">
        <h3 style={{ margin: "0 0 12px", fontSize: "15px", fontWeight: "700" }}>
          <TrendingUp
            size={16}
            style={{
              display: "inline",
              marginRight: "8px",
              verticalAlign: "middle",
            }}
          />
          How It Works
        </h3>
        <ol
          style={{
            margin: "0",
            paddingLeft: "20px",
            display: "flex",
            flexDirection: "column",
            gap: "8px",
          }}
        >
          <li
            style={{
              fontSize: "13px",
              color: "var(--text-muted)",
              lineHeight: "1.6",
            }}
          >
            Upload your resume — we extract skills, education, and experience
          </li>
          <li
            style={{
              fontSize: "13px",
              color: "var(--text-muted)",
              lineHeight: "1.6",
            }}
          >
            Our AI matches you with relevant founders based on shared background
          </li>
          <li
            style={{
              fontSize: "13px",
              color: "var(--text-muted)",
              lineHeight: "1.6",
            }}
          >
            Review personalized email drafts with transparent fact sources
          </li>
          <li
            style={{
              fontSize: "13px",
              color: "var(--text-muted)",
              lineHeight: "1.6",
            }}
          >
            Send (test mode) and track all outreach in one place
          </li>
        </ol>
      </section>
    </div>
  );
}
