import React, { useState } from "react";
import ResumeUpload from "./components/ResumeUpload";
import InterviewQuestions from "./components/InterviewQuestions";
import Chatbot from "./components/Chatbot";

/**
 * Top-level app. Manages which resume is currently active and which tab
 * (Upload/Score, Interview Prep, Chatbot) is shown. The two latter tabs
 * are locked until a resume has been successfully uploaded & scored.
 */
export default function App() {
  const [resume, setResume] = useState(null);
  const [tab, setTab] = useState("upload");

  return (
    <div className="app-container">
      <div className="app-header">
        <h1>🧠 AI Resume Analyzer & Interview Prep</h1>
        <p>Upload a resume → get an ATS score → generate interview questions → chat with an AI coach.</p>
      </div>

      <div className="tabs">
        <button className={`tab-btn ${tab === "upload" ? "active" : ""}`} onClick={() => setTab("upload")}>
          1. Upload & Score
        </button>
        <button
          className={`tab-btn ${tab === "interview" ? "active" : ""}`}
          onClick={() => resume && setTab("interview")}
          disabled={!resume}
        >
          2. Interview Prep
        </button>
        <button
          className={`tab-btn ${tab === "chat" ? "active" : ""}`}
          onClick={() => resume && setTab("chat")}
          disabled={!resume}
        >
          3. Chatbot
        </button>
      </div>

      {tab === "upload" && <ResumeUpload onResumeReady={setResume} />}
      {tab === "interview" && resume && <InterviewQuestions resume={resume} />}
      {tab === "chat" && resume && <Chatbot resume={resume} />}
    </div>
  );
}
