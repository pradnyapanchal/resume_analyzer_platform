import React, { useState } from "react";
import { uploadResume, rescoreResume } from "../api/api";

/**
 * Handles: choosing a PDF, pasting a job description, uploading, and
 * displaying the returned ATS score + keyword feedback.
 * Calls onResumeReady(resume) once a resume has been successfully processed,
 * so the parent App can unlock the Interview Questions and Chatbot tabs.
 */
export default function ResumeUpload({ onResumeReady }) {
  const [file, setFile] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [resume, setResume] = useState(null);

  const handleUpload = async () => {
    if (!file) {
      setError("Please choose a PDF resume first.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const res = await uploadResume(file, jobDescription);
      setResume(res.data);
      onResumeReady(res.data);
    } catch (err) {
      setError(err.response?.data?.error || "Upload failed. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  const handleRescore = async () => {
    if (!resume) return;
    setLoading(true);
    setError("");
    try {
      const res = await rescoreResume(resume.id, jobDescription);
      setResume(res.data);
      onResumeReady(res.data);
    } catch (err) {
      setError(err.response?.data?.error || "Re-scoring failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2>1. Upload Resume</h2>

      <div className="file-drop">
        <input
          type="file"
          accept="application/pdf"
          onChange={(e) => setFile(e.target.files[0])}
        />
        <p style={{ marginTop: 8, marginBottom: 0, fontSize: 13 }}>
          {file ? file.name : "Choose a PDF resume"}
        </p>
      </div>

      <label style={{ fontSize: 13, color: "#94a3b8" }}>
        Job description (optional — improves scoring accuracy)
      </label>
      <textarea
        value={jobDescription}
        onChange={(e) => setJobDescription(e.target.value)}
        placeholder="Paste the target job description here..."
      />

      {error && <div className="error-box">{error}</div>}

      <div>
        <button onClick={handleUpload} disabled={loading}>
          {loading ? "Processing..." : "Upload & Analyze"}
        </button>
        {resume && (
          <button onClick={handleRescore} disabled={loading} style={{ marginLeft: 10 }}>
            Re-score with updated JD
          </button>
        )}
      </div>

      {resume && resume.ats_score !== null && (
        <div style={{ marginTop: 24 }}>
          <div className="score-ring">
            <div className="score-number">{resume.ats_score}%</div>
            <div>
              <div style={{ fontWeight: 600 }}>ATS Match Score</div>
              <div style={{ fontSize: 13, color: "#94a3b8" }}>
                {resume.ats_feedback?.keyword_score != null
                  ? `Keyword: ${resume.ats_feedback.keyword_score}% · Semantic: ${resume.ats_feedback.semantic_score}%`
                  : "General resume quality score"}
              </div>
            </div>
          </div>

          {resume.ats_feedback?.matched_keywords?.length > 0 && (
            <div style={{ marginTop: 14 }}>
              <div style={{ fontSize: 13, marginBottom: 4 }}>Matched:</div>
              {resume.ats_feedback.matched_keywords.map((k) => (
                <span key={k} className="tag matched">{k}</span>
              ))}
            </div>
          )}

          {resume.ats_feedback?.missing_keywords?.length > 0 && (
            <div style={{ marginTop: 10 }}>
              <div style={{ fontSize: 13, marginBottom: 4 }}>Missing:</div>
              {resume.ats_feedback.missing_keywords.map((k) => (
                <span key={k} className="tag missing">{k}</span>
              ))}
            </div>
          )}

          {resume.ats_feedback?.tips?.length > 0 && (
            <ul style={{ marginTop: 14, fontSize: 14, color: "#cbd5e1" }}>
              {resume.ats_feedback.tips.map((tip, i) => (
                <li key={i}>{tip}</li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
