import React, { useState } from "react";

export default function AISmartURLShortener() {
  const API = "http://127.0.0.1:5000";
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState("");
  const [url, setUrl] = useState("");
  const [result, setResult] = useState(null);
  const [analytics, setAnalytics] = useState(null);

  const cardStyle = {
    maxWidth: "700px",
    margin: "40px auto",
    padding: "30px",
    borderRadius: "20px",
    background: "rgba(255,255,255,0.15)",
    backdropFilter: "blur(15px)",
    boxShadow: "0 8px 32px rgba(0,0,0,0.25)",
    color: "white",
    fontFamily: "Arial, sans-serif"
  };

  const inputStyle = {
    width: "100%",
    padding: "14px",
    margin: "8px 0",
    borderRadius: "10px",
    border: "none",
    fontSize: "16px"
  };

  const buttonStyle = {
    width: "100%",
    padding: "14px",
    marginTop: "10px",
    borderRadius: "10px",
    border: "none",
    background: "#6366f1",
    color: "white",
    fontSize: "16px",
    cursor: "pointer"
  };

  const registerUser = async () => {
    const res = await fetch(`${API}/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();
    alert(data.message || data.error);
  };

  const loginUser = async () => {
    const res = await fetch(`${API}/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();
    if (data.access_token) {
      setToken(data.access_token);
      alert("Login successful!");
    }
  };

  const shortenUrl = async () => {
    const res = await fetch(`${API}/shorten`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ url }),
    });
    const data = await res.json();
    setResult(data);
  };

  const loadAnalytics = async () => {
    const res = await fetch(`${API}/analytics`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    const data = await res.json();
    setAnalytics(data);
  };

  return (
    <div style={{ minHeight: "100vh", background: "linear-gradient(135deg, #0f172a, #1d4ed8)", padding: "20px" }}>
      <div style={cardStyle}>
        <h1 style={{ fontSize: "36px", textAlign: "center", marginBottom: "8px" }}>AI Smart URL Shortener</h1>
        <p style={{ textAlign: "center", fontSize: "18px", opacity: 0.85 }}>React + Flask + Gemini Powered</p>

        <h2>Account</h2>
        <input style={inputStyle} placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} />
        <input style={inputStyle} type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
        <button style={buttonStyle} onClick={registerUser}>Register</button>
        <button style={{ ...buttonStyle, background: "#16a34a" }} onClick={loginUser}>Login</button>

        <h2 style={{ marginTop: "30px" }}>Shorten Your URL</h2>
        <input style={inputStyle} placeholder="Paste your long URL here" value={url} onChange={(e) => setUrl(e.target.value)} />
        <button style={{ ...buttonStyle, background: "#9333ea" }} onClick={shortenUrl}>Generate Short URL</button>

        {result && (
          <div style={{ marginTop: "20px", padding: "15px", background: "rgba(255,255,255,0.1)", borderRadius: "12px" }}>
            <p><b>Short URL:</b> <a href={result.short_url} target="_blank" rel="noreferrer" style={{ color: "#93c5fd" }}>{result.short_url}</a></p>
            <p><b>AI Safety:</b> {result.ai_safety}</p>
          </div>
        )}

        <button style={{ ...buttonStyle, background: "#ea580c" }} onClick={loadAnalytics}>View Analytics</button>

        {analytics && (
          <pre style={{ marginTop: "15px", background: "rgba(0,0,0,0.2)", padding: "15px", borderRadius: "12px", overflow: "auto" }}>
            {JSON.stringify(analytics, null, 2)}
          </pre>
        )}
      </div>
    </div>
  );
}