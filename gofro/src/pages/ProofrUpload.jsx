import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Upload, CheckCircle, AlertCircle } from "lucide-react";

export default function ProofrUpload() {
  const navigate = useNavigate();
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile && selectedFile.type === "application/pdf") {
      setFile(selectedFile);
      setError(null);
    } else {
      setError("Please upload a PDF file");
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setError(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("http://localhost:5000/api/upload-resume", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (data.success) {
        setProfile(data.profile);
        // Save profile_id to localStorage
        localStorage.setItem("proofr_profile_id", data.profile_id);
        
        // Auto-navigate after 2 seconds
        setTimeout(() => {
          navigate(`/console/matches?profile_id=${data.profile_id}`);
        }, 2000);
      } else {
        setError(data.error || "Upload failed");
      }
    } catch (err) {
      setError("Failed to connect to server. Make sure backend is running.");
      console.error(err);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="page">
      <div className="page__header">
        <div>
          <h1>Upload Your Resume</h1>
          <p className="page__subtitle">
            Upload your PDF resume to extract your profile and find matching founders
          </p>
        </div>
      </div>

      <div className="card upload-card">
        {!profile ? (
          <>
            <div
              style={{
                border: "2px dashed var(--border)",
                borderRadius: "var(--radius)",
                padding: "48px 24px",
                textAlign: "center",
                background: "var(--bg)",
                cursor: "pointer",
              }}
              onClick={() => document.getElementById("file-input").click()}
            >
              <Upload
                size={48}
                style={{ color: "var(--accent)", margin: "0 auto 16px" }}
              />
              <p style={{ fontSize: "15px", marginBottom: "8px", color: "var(--text)" }}>
                {file ? file.name : "Click to upload or drag and drop"}
              </p>
              <p style={{ fontSize: "13px", color: "var(--text-muted)" }}>
                PDF only, max 5MB
              </p>
              <input
                id="file-input"
                type="file"
                accept=".pdf"
                onChange={handleFileChange}
                style={{ display: "none" }}
              />
            </div>

            {error && (
              <div className="banner banner--error">
                <AlertCircle size={16} style={{ display: "inline", marginRight: "8px" }} />
                {error}
              </div>
            )}

            {file && (
              <button
                className="btn btn--primary"
                onClick={handleUpload}
                disabled={uploading}
              >
                {uploading ? (
                  <>
                    <div className="spinner" style={{ width: "16px", height: "16px" }} />
                    Analyzing Resume...
                  </>
                ) : (
                  <>
                    <Upload size={16} />
                    Upload & Extract Profile
                  </>
                )}
              </button>
            )}
          </>
        ) : (
          <div>
            <div className="banner banner--success" style={{ marginBottom: "24px" }}>
              <CheckCircle size={16} style={{ display: "inline", marginRight: "8px" }} />
              Profile extracted successfully! Redirecting to matches...
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
              <div>
                <div className="stat-card__label">Name</div>
                <p style={{ margin: "4px 0", fontSize: "15px" }}>{profile.name}</p>
              </div>

              {profile.email && (
                <div>
                  <div className="stat-card__label">Email</div>
                  <p style={{ margin: "4px 0", fontSize: "15px", fontFamily: "var(--font-mono)" }}>
                    {profile.email}
                  </p>
                </div>
              )}

              <div>
                <div className="stat-card__label">Skills ({profile.skills?.length || 0})</div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", marginTop: "8px" }}>
                  {profile.skills?.slice(0, 10).map((skill, i) => (
                    <span
                      key={i}
                      style={{
                        padding: "4px 10px",
                        background: "var(--accent-soft)",
                        color: "var(--accent)",
                        borderRadius: "6px",
                        fontSize: "12px",
                        fontWeight: "600",
                      }}
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <div className="stat-card__label">Education ({profile.education?.length || 0})</div>
                {profile.education?.slice(0, 2).map((edu, i) => (
                  <p key={i} style={{ margin: "4px 0", fontSize: "13px", color: "var(--text-muted)" }}>
                    {edu.substring(0, 100)}
                    {edu.length > 100 ? "..." : ""}
                  </p>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="card" style={{ background: "var(--accent-soft)", borderColor: "rgba(45, 212, 191, 0.3)" }}>
        <p style={{ fontSize: "13px", color: "var(--accent)", margin: 0 }}>
          <strong>What we extract:</strong> Name, email, skills, education, and work experience.
          Your data is processed securely and never shared.
        </p>
      </div>
    </div>
  );
}
