
import { useEffect, useRef, useState } from "react";

import type { FormEvent } from "react";

import {
  analyzeQuestion,
  getAnalyticsHealth,
} from "../services/analyticsApi";

import type {
  ChatMessage,
  AnalyticsHealth,
} from "../types/analytics";

import AnalyticsResult from "./AnalyticsResult";

import "./AnalyticsChat.css";

const suggestedQuestions = [
  "How many unique customers do we have?",
  "How many orders are there?",
  "Show orders by status",
  "Show monthly product sales",
  "Show the top 5 product categories",
];

export default function AnalyticsChat() {

  const [question, setQuestion] = useState("");

  const [messages, setMessages] =
    useState<ChatMessage[]>([]);

  const [loading, setLoading] = useState(false);

  const [health, setHealth] =
    useState<AnalyticsHealth | null>(null);

  const [healthError, setHealthError] =
    useState(false);

  const [elapsed, setElapsed] = useState(0);

  const bottomRef = useRef<HTMLDivElement>(null);

  const inFlight = useRef(false);

  useEffect(() => {

    let active = true;

    getAnalyticsHealth()
      .then((result) => {
        if (active) setHealth(result);
      })
      .catch(() => {
        if (active) setHealthError(true);
      });

    return () => {
      active = false;
    };

  }, []);

  useEffect(() => {

    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });

  }, [messages, loading]);

  useEffect(() => {

    if (!loading) return;

    const timer = setInterval(() => {

      setElapsed((previous) => previous + 1);

    }, 1000);

    return () => clearInterval(timer);

  }, [loading]);

  async function sendQuestion(text: string) {

    const trimmed = text.trim();

    if (
      trimmed.length < 3 ||
      inFlight.current
    ) return;

    inFlight.current = true;

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: trimmed,
      timestamp: new Date().toISOString(),
    };

    setMessages((previous) => [
      ...previous,
      userMessage,
    ]);

    setQuestion("");
    setElapsed(0);
    setLoading(true);

    try {

      const result = await analyzeQuestion(trimmed);

      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content:
          result.explanation ||
          "Analytics response",
        timestamp: new Date().toISOString(),
        analytics: result,
      };

      setMessages((previous) => [
        ...previous,
        assistantMessage,
      ]);

    } catch (error) {

      const errorMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content:
          error instanceof Error
            ? error.message
            : "Unable to connect to the backend.",
        timestamp: new Date().toISOString(),
      };

      setMessages((previous) => [
        ...previous,
        errorMessage,
      ]);

    } finally {

      setLoading(false);

      inFlight.current = false;

    }
  }

  function handleSubmit(event: FormEvent) {

    event.preventDefault();

    void sendQuestion(question);

  }

  return (

    <section className="analytics-chat">

      <header className="chat-header">

        <div>
          <h2>Analytics Assistant</h2>
          <p>Ask questions about your data.</p>
        </div>

        <span className="connection-status">

          {health?.analytics_ready
            ? "● Connected"
            : healthError
              ? "● Offline"
              : health
                ? "● Degraded"
                : "Checking connection..."}

        </span>

      </header>

      <div className="chat-messages">

        {messages.length === 0 && (

          <div className="chat-welcome">

            <h2>What would you like to explore?</h2>

            <p>
              Ask questions about customers,
              orders, products, and sales.
            </p>

            <div className="suggested-questions">

              {suggestedQuestions.map((item) => (

                <button
                  key={item}
                  disabled={loading}
                  onClick={() => sendQuestion(item)}
                >
                  {item}
                </button>

              ))}

            </div>

          </div>

        )}

        {messages.map((message) => (

          <div
            key={message.id}
            className={`chat-message ${message.role}`}
          >

            <div className="message-label">

              {message.role === "user"
                ? "You"
                : "Analytics Assistant"}

            </div>

            {message.analytics ? (

              <AnalyticsResult
                result={message.analytics}
              />

            ) : (

              <p>{message.content}</p>

            )}

          </div>

        ))}

        {loading && (

          <div className="chat-message assistant">

            <div className="message-label">
              Analytics Assistant
            </div>

            <div className="loading-indicator">

              <span className="spinner" />

              <span>
                Analyzing your question...
                {" "}{elapsed}s
              </span>

            </div>

          </div>

        )}

        <div ref={bottomRef} />

      </div>

      <form
        className="chat-input-form"
        onSubmit={handleSubmit}
      >

        <input
          value={question}
          maxLength={2000}
          onChange={(event) =>
            setQuestion(event.target.value)
          }
          placeholder="Ask a question about your data..."
          disabled={loading}
        />

        <button
          type="submit"
          disabled={
            loading ||
            question.trim().length < 3
          }
        >
          {loading ? "Analyzing..." : "Send"}
        </button>

      </form>

    </section>

  );
}
