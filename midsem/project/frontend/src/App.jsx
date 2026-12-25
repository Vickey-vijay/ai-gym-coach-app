import { useEffect, useRef, useState } from "react";

function CoachMark() {
  return (
    <svg
      aria-hidden="true"
      className="coach-mark"
      viewBox="0 0 40 40"
      fill="none"
    >
      <path d="M8 14v12M13 10v20M27 10v20M32 14v12M13 20h14" />
    </svg>
  );
}

function ChatMessage({ message }) {
  const isCoach = message.role === "assistant";
  const rowClass = isCoach ? "message-row-coach" : "message-row-user";
  const bubbleClass = isCoach ? "coach-bubble" : "user-bubble";
  return (
    <article className={"message-row " + rowClass}>
      <div className="message-ident">{isCoach ? "COACH" : "YOU"}</div>
      <div className={"message-bubble " + bubbleClass}>{message.content}</div>
    </article>
  );
}

export default function App() {
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [failedRequest, setFailedRequest] = useState(null);
  const inputRef = useRef(null);
  const endRef = useRef(null);

  const starterPrompts = [
    "Help me plan a simple 3-day gym routine.",
    "How do I do a squat with good form?",
    "What should I do for a warm-up?",
  ];

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, isLoading]);

  async function requestCoach(message, history) {
    setError("");
    setIsLoading(true);

    try {
      const response = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, history }),
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(
          typeof payload.detail === "string"
            ? payload.detail
            : "The coach could not complete that request. Please try again.",
        );
      }
      if (typeof payload.reply !== "string" || !payload.reply.trim()) {
        throw new Error("The coach returned an empty reply. Please try again.");
      }
      setMessages((current) => [
        ...current,
        { role: "assistant", content: payload.reply.trim() },
      ]);
      setFailedRequest(null);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "The coach could not be reached. Check that the app is running.",
      );
      setFailedRequest({ message, history });
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  }

  async function sendMessage(event) {
    event.preventDefault();
    const message = draft.trim();
    if (!message || isLoading) return;

    const history = messages.map(({ role, content }) => ({ role, content }));
    setMessages((current) => [...current, { role: "user", content: message }]);
    setDraft("");
    setFailedRequest(null);
    await requestCoach(message, history);
  }

  async function retryFailedRequest() {
    if (!failedRequest || isLoading) return;
    await requestCoach(failedRequest.message, failedRequest.history);
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  }

  function startNewChat() {
    setMessages([]);
    setDraft("");
    setError("");
    inputRef.current?.focus();
  }

  return (
    <div className="page-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="AI Gym Coach home">
          <span className="mark-wrap">
            <CoachMark />
          </span>
          <span className="brand-copy">
            <span className="brand-name">AI Gym Coach</span>
            <span className="brand-caption">PRACTICAL TRAINING GUIDANCE</span>
          </span>
        </a>
        <div className="session-badge">
          <span className="status-dot" />
          SESSION ONLY
        </div>
      </header>

      <main className="main-content">
        <section className="intro" aria-labelledby="page-title">
          <p className="eyebrow">YOUR TRAINING DESK</p>
          <h1 id="page-title">A better question makes a better workout.</h1>
          <p className="intro-copy">
            Tell the coach what you are working toward. It will ask for the
            details it needs before suggesting a routine.
          </p>
        </section>

        <section className="chat-panel" aria-label="Coach conversation">
          <div className="chat-heading">
            <div>
              <span className="chat-heading-label">CONVERSATION</span>
              <span className="chat-heading-subtitle">
                General fitness guidance
              </span>
            </div>
            <div className="chat-heading-tools">
              <span className="no-save-label">NOT SAVED</span>
              {messages.length > 0 && (
                <button className="text-button" type="button" onClick={startNewChat}>
                  New chat
                </button>
              )}
            </div>
          </div>

          <div
            className={"conversation " + (messages.length === 0 ? "conversation-empty" : "")}
            aria-live="polite"
            aria-relevant="additions text"
          >
            {messages.length === 0 ? (
              <div className="empty-state">
                <span className="empty-rule" />
                <h2>Start with your goal.</h2>
                <p>
                  For a routine, include your experience and how many days a
                  week you can train. The coach will ask for anything missing.
                </p>
                <div className="starter-prompts" aria-label="Try a starter question">
                  {starterPrompts.map((prompt) => (
                    <button
                      className="prompt-chip"
                      key={prompt}
                      type="button"
                      onClick={() => {
                        setDraft(prompt);
                        inputRef.current?.focus();
                      }}
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <div className="message-list">
                {messages.map((message, index) => (
                  <ChatMessage
                    key={message.role + "-" + index}
                    message={message}
                  />
                ))}
                {isLoading && (
                  <div className="message-row message-row-coach" role="status">
                    <div className="message-ident">COACH</div>
                    <div className="message-bubble coach-bubble loading-copy">
                      Thinking through your question
                      <span className="loading-mark" aria-hidden="true">
                        …
                      </span>
                    </div>
                  </div>
                )}
                <div ref={endRef} />
              </div>
            )}
          </div>

          {error && (
            <div className="error-notice" role="alert">
              <span className="error-label">COACH UNAVAILABLE</span>
              <span>{error}</span>
              {failedRequest && (
                <button
                  className="retry-button"
                  type="button"
                  onClick={retryFailedRequest}
                  disabled={isLoading}
                >
                  Try again
                </button>
              )}
            </div>
          )}

          <form className="composer" onSubmit={sendMessage}>
            <label htmlFor="message-input">YOUR MESSAGE</label>
            <div className="composer-row">
              <textarea
                id="message-input"
                ref={inputRef}
                value={draft}
                onChange={(event) => setDraft(event.target.value)}
                onKeyDown={handleKeyDown}
                maxLength={2000}
                placeholder="Ask about a routine or an exercise…"
                rows={2}
                disabled={isLoading}
              />
              <button
                className="send-button"
                type="submit"
                disabled={!draft.trim() || isLoading}
              >
                <span>{isLoading ? "SENDING" : "SEND"}</span>
                <span aria-hidden="true" className="send-arrow">
                  →
                </span>
              </button>
            </div>
            <div className="composer-foot">
              <span>ENTER TO SEND · SHIFT + ENTER FOR A NEW LINE</span>
              <span>{draft.length}/2000</span>
            </div>
          </form>
        </section>

        <footer className="safety-note">
          <span className="safety-rule" />
          <p>
            General fitness information only. Stop if movement causes pain and
            speak with a doctor or physiotherapist.
          </p>
        </footer>
      </main>
    </div>
  );
}
