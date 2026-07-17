import React, { useState } from "react";
import { generateInterviewQuestions } from "../api/api";

/**
 * Lets the user pick an LLM provider (OpenAI/Llama) and generate a fresh
 * batch of interview questions tailored to the uploaded resume.
 */
export default function InterviewQuestions({ resume }) {
  const [questions, setQuestions] = useState([]);
  const [provider, setProvider] = useState("openai");
  const [numQuestions, setNumQuestions] = useState(8);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleGenerate = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await generateInterviewQuestions(resume.id, numQuestions, provider);
      setQuestions(res.data);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to generate questions.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2>2. AI Interview Questions</h2>

      <div className="provider-select">
        <label>
          <input
            type="radio"
            checked={provider === "openai"}
            onChange={() => setProvider("openai")}
          />
          ChatGPT (OpenAI)
        </label>
        <label>
          <input
            type="radio"
            checked={provider === "llama"}
            onChange={() => setProvider("llama")}
          />
          Llama
        </label>
      </div>

      <div>
        <label style={{ fontSize: 13, color: "#94a3b8", marginRight: 8 }}>
          Number of questions:
        </label>
        <input
          type="text"
          style={{ width: 60, display: "inline-block" }}
          value={numQuestions}
          onChange={(e) => setNumQuestions(e.target.value.replace(/\D/g, "") || "1")}
        />
      </div>

      {error && <div className="error-box">{error}</div>}

      <button onClick={handleGenerate} disabled={loading}>
        {loading ? "Generating..." : "Generate Interview Questions"}
      </button>

      <div style={{ marginTop: 18 }}>
        {questions.map((q) => (
          <div className="question-item" key={q.id}>
            <div className="category">{q.category}</div>
            <div>{q.question_text}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
