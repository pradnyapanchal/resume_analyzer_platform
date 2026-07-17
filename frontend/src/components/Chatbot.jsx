import React, { useState, useEffect, useRef } from "react";
import { sendChatMessage, getChatHistory } from "../api/api";

/**
 * Interactive chatbot. Loads any prior chat history for this resume on
 * mount, then lets the user chat with the LLM (which has the resume's
 * text as context, per resumeapp/utils/chatbot.py).
 */
export default function Chatbot({ resume }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [provider, setProvider] = useState("openai");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    getChatHistory(resume.id).then((res) => setMessages(res.data)).catch(() => {});
  }, [resume.id]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    const text = input.trim();
    if (!text) return;
    setInput("");
    setError("");
    // optimistic UI: show the user's message immediately
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setLoading(true);
    try {
      const res = await sendChatMessage(resume.id, text, provider);
      setMessages(res.data);
    } catch (err) {
      setError(err.response?.data?.error || "Chat failed.");
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleSend();
  };

  return (
    <div className="card">
      <h2>3. Career Chatbot</h2>

      <div className="provider-select">
        <label>
          <input type="radio" checked={provider === "openai"} onChange={() => setProvider("openai")} />
          ChatGPT (OpenAI)
        </label>
        <label>
          <input type="radio" checked={provider === "llama"} onChange={() => setProvider("llama")} />
          Llama
        </label>
      </div>

      {error && <div className="error-box">{error}</div>}

      <div className="chat-window">
        {messages.length === 0 && (
          <p style={{ color: "#64748b", fontSize: 14 }}>
            Ask anything — "How should I explain a career gap?" or "Rewrite my summary for a PM role."
          </p>
        )}
        {messages.map((m, i) => (
          <div key={m.id || i} className={`chat-bubble ${m.role}`}>
            {m.content}
          </div>
        ))}
        {loading && <div className="chat-bubble assistant">Thinking...</div>}
        <div ref={bottomRef} />
      </div>

      <div className="chat-input-row">
        <input
          type="text"
          placeholder="Type a message..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button onClick={handleSend} disabled={loading}>Send</button>
      </div>
    </div>
  );
}
