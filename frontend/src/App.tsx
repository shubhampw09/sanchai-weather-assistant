import React from "react";
import { Chat } from "./components/Chat";

export default function App() {
  return (
    <div className="app">
      <div className="header">
        <div className="title">SanchAI Weather Assistant</div>
        <div style={{ opacity: 0.75, fontSize: 12 }}>React + FastAPI</div>
      </div>
      <Chat />
    </div>
  );
}
