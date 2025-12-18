import React, { useEffect, useRef, useState } from "react";
import { sendMessage } from "../api";

type Msg = { role: "user" | "bot"; text: string };

export function Chat() {
  const [messages, setMessages] = useState<Msg[]>([
    { role: "bot", text: "Hi! Ask me: What's the weather in Pune today?" },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight });
  }, [messages, loading]);

  async function onSend() {
    const text = input.trim();
    if (!text || loading) return;

    setMessages((m) => [...m, { role: "user", text }]);
    setInput("");
    setLoading(true);

    try {
      const answer = await sendMessage(text);
      setMessages((m) => [...m, { role: "bot", text: answer }]);
    } catch (e: any) {
      setMessages((m) => [...m, { role: "bot", text: `Error: ${e?.message || e}` }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <div ref={listRef} className="messages">
        {messages.map((m, idx) => (
          <div key={idx} className={`msg ${m.role === "user" ? "user" : "bot"}`}>
            {m.text}
          </div>
        ))}
        {loading && <div className="msg bot">Thinking…</div>}
      </div>

      <div className="composer">
        <input
          type="text"
          placeholder='Type: "weather of pune today?"'
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => (e.key === "Enter" ? onSend() : null)}
        />
        <button onClick={onSend} disabled={loading || !input.trim()}>
          Send
        </button>
      </div>

      <div className="hint">
        Backend: FastAPI + LangChain agent + OpenRouter LLM + Open-Meteo weather tool.

Debug: GET /api/weather?city=Pune (no LLM required).

Frontend: you can set VITE_API_BASE to point to the backend port (e.g. http://127.0.0.1:8001).
      </div>
    </div>
  );
}
